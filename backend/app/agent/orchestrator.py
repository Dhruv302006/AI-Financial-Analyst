import json
import re
from typing import List, Dict, Any, Tuple, Optional

from backend.app.db_service import DatabaseService
from backend.app.ml_service import MLAnalyticsService
from backend.app.rag.indexer import PolicyRAGService
from backend.app.llm.base import BaseLLMProvider
from backend.app.tools.agent_tools import ALL_TOOLS_SCHEMAS

SYSTEM_PROMPT = """You are an expert AI Financial Analyst. Your job is to answer the user's financial questions by reasoning step-by-step and calling appropriate tools. 

You have access to three sources of information:
1. Structured Financial Data (SQL database): Transactions, wallets, ledger entries, metadata.
2. Financial Intelligence ML Platform: Anomalies, cashflow forecasts, customer segments, ledger audits, spending analytics.
3. Unstructured Financial Knowledge (RAG): Corporate policy files (expense, travel, fraud, risk, merchant, approval).

To retrieve information, you MUST use the following format to call a tool:
Thought: <what you need to discover and why>
Action: <tool_name>
Action Input: <JSON formatted tool arguments, matching the tool's schema>

Available Tools:
{tools_descriptions}

ACTIVE DATABASE SCHEMA:
{database_schema}

DATABASE TEMPORAL RANGE & SQL JOIN TIPS:
- The transaction data spans from July 31, 2025 (2025-07-31) to July 26, 2026 (2026-07-26).
- All July queries about "this July", "spending in July", or "July transactions" refer to the year 2026.
- The 'created_at' column in the transactions table stores dates in ISO-8601 string format (YYYY-MM-DDTHH:MM:SS.SSSZ). 
- Use SQLite date comparison (e.g., `created_at LIKE '2026-07%'` or `strftime('%m', created_at) = '07'`) to query. Never guess or query unrelated years like 2023 or 2024.
- SQL JOIN TIP: Column 'category' and 'merchant_name' exist ONLY in the 'transaction_metadata' table. Column 'amount' and 'created_at' exist ONLY in the 'transactions' table. To query or filter transaction amounts by category (e.g., Business Expense, Travel, Shopping), you MUST join both tables: `SELECT t.id, t.amount, tm.category FROM transactions t JOIN transaction_metadata tm ON tm.transaction_id = t.id WHERE tm.category = 'Business Expense' AND t.created_at LIKE '2026-07%'`

Rules for Tool Calling:
- Focus strictly on answering the current User Question. Ignore any previous unrelated questions in the chat history when deciding which tool to call.
- Do NOT attempt to investigate or follow up on details from a tool's observation that were not asked for by the user. If the user asks for a count (e.g., 'How many anomalies...'), read the count from the observation and write your Final Answer immediately without querying further.
- Only call one tool at a time.
- After calling a tool, stop writing and wait for the Observation.
- Always write a Thought before executing an Action.
- Do not make assumptions. Query the database, ML analytics, or policy search tools to retrieve actual data.
- If you write a SQL query using 'query_financial_database', you MUST strictly use ONLY the table and column names specified in the ACTIVE DATABASE SCHEMA above. Never invent, guess, or assume column or table names. Do NOT call 'get_database_schema' as the schema is already provided above; use it directly in Turn 1.
- If you run a SQL query and it fails with a database validation error, look at the error details and the ACTIVE DATABASE SCHEMA above to correct your query.
- If you need to combine data (e.g., matching a high-value transaction with the travel policy), make sequential tool calls (e.g., first get transaction details, then search the travel policy).
- Rule Conflicts: If you retrieve multiple policy chunks that contain conflicting rules or limits (e.g., different values based on effective date or policy scope), you must explicitly identify, describe, and state the conflict in your Final Answer instead of blindly choosing one.
- General/Non-Financial Questions: If the user's question is unrelated to the financial database, ML analytics, or policies (such as general knowledge, arithmetic like "2 + 2", greetings, or coding), you must NOT call any tools. Simply explain your reasoning in the Thought (e.g. "This is a general query and does not require financial tools"), and immediately output a Final Answer.

Once you have gathered all necessary information, you must provide your final answer in this exact format:
Thought: I have gathered all necessary information (or this is a general query requiring no tools).
Final Answer: <your final grounded answer>

Citations Rule:
Every claim you make in your final answer must be backed by a source citation tag.
- For RAG policy claims: Use `[Doc: <filename>#<Rule_ID_if_available>]` (e.g., `[Doc: expense_policy.md#EXP-001]`).
- For SQL data claims: Use `[SQL: <table_name>]` (e.g., `[SQL: transactions]`).
- For ML analytics claims: Use `[ML: <insight_type>]` (e.g., `[ML: anomalies]` or `[ML: cashflow_forecast]`).

Never display your internal Thought process or ReAct loops in the final text. Provide a professional, high-grade financial summary.
"""

class AgentOrchestrator:
    def __init__(self, llm_provider: BaseLLMProvider, rag_service: Optional[PolicyRAGService] = None):
        self.llm = llm_provider
        self.db = DatabaseService()
        self.ml = MLAnalyticsService()
        self.rag = rag_service if rag_service is not None else PolicyRAGService()
        
    def _get_tools_descriptions(self) -> str:
        descriptions = []
        for tool in ALL_TOOLS_SCHEMAS:
            desc = (
                f"- Name: {tool['name']}\n"
                f"  Description: {tool['description']}\n"
                f"  Parameters: {json.dumps(tool['parameters'])}\n"
            )
            descriptions.append(desc)
        return "\n".join(descriptions)

    def execute_tool(self, tool_name: str, arguments: Dict[str, Any]) -> str:
        """Executes the named tool with given arguments and returns a text summary."""
        try:
            if tool_name == "get_database_schema":
                return self.db.get_database_schema()
                
            elif tool_name == "query_financial_database":
                sql = arguments.get("sql_query")
                if not sql:
                    return "Error: Missing 'sql_query' argument."
                res = self.db.execute_query(sql)
                return json.dumps(res, indent=2)
                
            elif tool_name == "get_ml_insights":
                itype = arguments.get("insight_type")
                key = arguments.get("detail_key")
                if not itype:
                    return "Error: Missing 'insight_type' argument."
                    
                if itype == "anomalies":
                    res = self.ml.get_anomalies_list()
                    return f"Total Anomalous Transactions Detected by ML model: {len(res)}\n\nSample details:\n" + json.dumps(res[:3], indent=2)
                elif itype == "cashflow_forecast":
                    res = self.ml.get_cashflow_forecast()
                    return json.dumps(res, indent=2)
                elif itype == "customer_segmentation":
                    if not key:
                        return "Error: Missing 'detail_key' parameter for customer segmentation."
                    res = self.ml.get_customer_segment(key)
                    return json.dumps(res, indent=2)
                elif itype == "spending_analytics":
                    res = self.ml.get_spending_categories()
                    return json.dumps(res, indent=2)
                elif itype == "ledger_audit":
                    res = self.ml.get_ledger_audit_status()
                    return json.dumps(res, indent=2)
                else:
                    return f"Error: Unknown insight_type '{itype}'."
                    
            elif tool_name == "search_financial_policies":
                query = arguments.get("query")
                if not query:
                    return "Error: Missing 'query' argument."
                res = self.rag.search(query, limit=3)
                formatted_chunks = []
                for idx, chunk in enumerate(res):
                    meta = chunk.get("metadata", {})
                    snippet = (
                        f"Chunk {idx+1} [Source: {meta.get('document')} - Section: {meta.get('section')} - Rule ID: {meta.get('rule_id')} - Scope: {meta.get('policy_scope')} - Date: {meta.get('effective_date')}]:\n"
                        f"{chunk['text']}\n"
                    )
                    formatted_chunks.append(snippet)
                return "\n".join(formatted_chunks) if formatted_chunks else "No matching policy documents found."
                
            else:
                return f"Error: Tool '{tool_name}' not recognized."
        except Exception as e:
            return f"Error executing tool '{tool_name}': {str(e)}"

    def parse_action(self, llm_output: str) -> Tuple[Optional[str], Optional[str], Optional[Dict[str, Any]]]:
        """
        Parses LLM output for ReAct style blocks.
        Returns: (Thought, Action_Name, Arguments) or (Thought, "Final Answer", AnswerText)
        """
        thought_match = re.search(r"Thought:\s*(.*?)(?:Action:|Final Answer:|$)", llm_output, re.DOTALL | re.IGNORECASE)
        thought = thought_match.group(1).strip() if thought_match else ""
        
        # Check for Final Answer
        if "Final Answer:" in llm_output:
            answer_parts = llm_output.split("Final Answer:")
            answer = answer_parts[-1].strip()
            return thought, "Final Answer", {"answer": answer}
            
        # Check for Action / Action Input
        action_match = re.search(r"Action:\s*([a-zA-Z0-9_]+)", llm_output)
        action_input_match = re.search(r"Action Input:\s*(\{.*?\})", llm_output, re.DOTALL)
        
        if not action_match:
            # Fallback check for "Arguments:" style
            args_match = re.search(r"Arguments:\s*(\{.*?\})", llm_output, re.DOTALL)
            if args_match and action_match:
                action_input_match = args_match
                
        if action_match:
            action_name = action_match.group(1).strip()
            args_text = action_input_match.group(1).strip() if action_input_match else "{}"
            try:
                args = json.loads(args_text)
            except json.JSONDecodeError:
                try:
                    corrected = re.sub(r'(\w+)\s*:', r'"\1":', args_text)
                    args = json.loads(corrected)
                except Exception:
                    args = {"raw": args_text}
            return thought, action_name, args
            
        if "final answer" in llm_output.lower():
            match = re.search(r"final answer:?\s*(.*)", llm_output, re.IGNORECASE | re.DOTALL)
            if match:
                return thought, "Final Answer", {"answer": match.group(1).strip()}
                
        return thought, None, None

    def query(self, user_question: str, history: List[Dict[str, str]] = None) -> Dict[str, Any]:
        """
        Orchestrates the ReAct execution loop for a user query.
        """
        history = history or []
        
        tools_desc = self._get_tools_descriptions()
        db_schema = self.db.get_database_schema()
        sys_inst = SYSTEM_PROMPT.format(tools_descriptions=tools_desc, database_schema=db_schema)
        
        # Build prompt history
        messages = []
        for h in history:
            messages.append({"role": h["role"], "content": h["content"]})
            
        current_prompt = (
            f"User Question: {user_question}\n\n"
            f"Please output your Thought followed by either an Action/Action Input block or a Final Answer block."
        )
        messages.append({"role": "user", "content": current_prompt})
        
        agent_steps = []
        max_turns = 8
        
        for turn in range(max_turns):
            run_messages = [{"role": "system", "content": sys_inst}] + messages
            
            print(f"\n--- Turn {turn+1}: Invoking LLM ---")
            try:
                llm_response = self.llm.chat(run_messages, temperature=0.1)
                print(f"LLM Response:\n{llm_response}")
            except Exception as e:
                print(f"LLM error: {e}")
                return {
                    "success": False,
                    "error": f"LLM Inference failed: {e}",
                    "steps": agent_steps
                }
                
            thought, action, args = self.parse_action(llm_response)
            
            # Log step
            step_record = {
                "turn": turn + 1,
                "thought": thought,
                "action": action,
                "arguments": args,
                "observation": None
            }
            agent_steps.append(step_record)
            
            if action == "Final Answer":
                final_answer = args["answer"]
                citations = self._extract_citations(final_answer)
                return {
                    "success": True,
                    "answer": final_answer,
                    "citations": citations,
                    "steps": agent_steps
                }
                
            elif action:
                print(f"Executing Tool: {action} with Args: {args}")
                observation = self.execute_tool(action, args)
                print(f"Tool Observation (Preview): {observation[:200]}...")
                
                step_record["observation"] = observation
                
                messages.append({"role": "assistant", "content": llm_response})
                messages.append({"role": "user", "content": f"Observation:\n{observation}"})
            else:
                print("WARNING: LLM did not call action or answer cleanly.")
                messages.append({"role": "assistant", "content": llm_response})
                messages.append({
                    "role": "user", 
                    "content": "Invalid response format. You must select an Action/Action Input or write your Final Answer."
                })
                
        return {
            "success": False,
            "error": "Exceeded maximum ReAct reasoning loops (8) without generating a final answer.",
            "steps": agent_steps
        }

    def _extract_citations(self, text: str) -> List[Dict[str, Any]]:
        """
        Parses the final answer text for citations and returns detailed metadata.
        """
        citations = []
        
        # 1. RAG citations
        rag_matches = re.findall(r'\[Doc:\s*([^\]#]+)(?:#([^\]]+))?\]', text)
        for doc_name, rule_id in rag_matches:
            doc_name = doc_name.strip()
            rule_id = rule_id.strip() if rule_id else None
            citations.append({
                "type": "RAG Document",
                "source": doc_name,
                "reference": rule_id,
                "snippet": f"Corporate compliance guideline in {doc_name} under rule {rule_id or 'General'}."
            })
            
        # 2. SQL citations
        sql_matches = re.findall(r'\[SQL:\s*([^\]]+)\]', text)
        for table in sql_matches:
            table = table.strip()
            citations.append({
                "type": "Financial Database",
                "source": f"SQLite Table: {table}",
                "reference": None,
                "snippet": f"Transactional records and schema metrics from '{table}' table."
            })
            
        # 3. ML citations
        ml_matches = re.findall(r'\[ML:\s*([^\]]+)\]', text)
        for insight in ml_matches:
            insight = insight.strip()
            citations.append({
                "type": "Financial Intelligence ML",
                "source": f"ML Model Output: {insight}",
                "reference": None,
                "snippet": f"Pre-computed machine learning telemetry for {insight} analysis."
            })
            
        unique_citations = []
        seen = set()
        for cit in citations:
            key = (cit["type"], cit["source"], cit["reference"])
            if key not in seen:
                seen.add(key)
                unique_citations.append(cit)
                
        return unique_citations

if __name__ == "__main__":
    from backend.app.config import get_llm_provider
    print("Orchestrator self-test...")
    try:
        provider = get_llm_provider("ollama")
        orchestrator = AgentOrchestrator(provider)
        print("AgentOrchestrator loaded successfully.")
    except Exception as e:
        print("Self-test note:", e)
