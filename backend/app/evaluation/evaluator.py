import os
import json
import time
from typing import List, Dict, Any

from backend.app.config import get_llm_provider
from backend.app.agent.orchestrator import AgentOrchestrator
from backend.app.evaluation.eval_dataset import EVAL_DATASET

class RAGEvaluator:
    def __init__(self):
        # We run the evaluator with the configured provider
        self.provider = get_llm_provider()
        self.orchestrator = AgentOrchestrator(self.provider)
        
        # Ensure RAG documents are indexed
        print("Ensuring RAG documents are indexed before running evaluation...")
        self.orchestrator.rag.index_documents()

    def evaluate_test_case(self, case: Dict[str, Any]) -> Dict[str, Any]:
        question = case["question"]
        expected_tools = case.get("expected_tools", [])
        target_rules = case.get("target_rules", [])
        
        print(f"\nEvaluating Case {case['id']} [{case['category'].upper()}]: '{question}'")
        
        start_time = time.time()
        res = self.orchestrator.query(question)
        latency = time.time() - start_time
        
        success = res.get("success", False)
        steps = res.get("steps", [])
        answer = res.get("answer", "")
        citations = res.get("citations", [])
        
        # 1. Evaluate Tool Selection
        executed_tools = [step["action"] for step in steps if step["action"] and step["action"] != "Final Answer"]
        
        tool_accuracy = 1.0
        for tool in expected_tools:
            if tool not in executed_tools:
                tool_accuracy = 0.0
                break
                
        # 2. Evaluate RAG Retrieval (Recall & MRR)
        # Find chunks retrieved in search_financial_policies tool calls
        retrieved_rules = []
        retrieved_ranks = [] # Ranks (1-indexed) of correct rules
        
        for step in steps:
            if step["action"] == "search_financial_policies":
                obs = step["observation"] or ""
                # Match standard rule IDs (like EXP-001) in Rule ID metadata
                found_rules = re.findall(r'Rule ID:\s*([A-Z]{3}-\d{3})', obs)
                for idx, r in enumerate(found_rules):
                    if r not in retrieved_rules:
                        retrieved_rules.append(r)
                    if r in target_rules:
                        retrieved_ranks.append(idx + 1)
                
                # Also check for Document IDs or target rules present in raw text chunks
                if target_rules:
                    for r in target_rules:
                        if r in obs:
                            if r not in retrieved_rules:
                                retrieved_rules.append(r)
                            # Keep rank 1 if retrieved
                            retrieved_ranks.append(1)
                            
        rag_recall = 0.0
        rag_mrr = 0.0
        
        if target_rules:
            matched_rules = [r for r in target_rules if r in retrieved_rules]
            rag_recall = len(matched_rules) / len(target_rules)
            
            if retrieved_ranks:
                first_rank = min(retrieved_ranks)
                rag_mrr = 1.0 / first_rank
        else:
            rag_recall = 1.0 # No target rules, RAG not expected or empty target
            rag_mrr = 1.0
            
        # 3. Evaluate Citation presence
        # Did the answer contain expected citation tags or document names?
        citation_check = True
        if target_rules:
            doc_name = case.get("target_document")
            for r in target_rules:
                if r in answer:
                    continue
                if doc_name and doc_name in answer:
                    continue
                citation_check = False
                break
                    
        return {
            "id": case["id"],
            "category": case["category"],
            "question": question,
            "success": success,
            "latency_sec": round(latency, 2),
            "executed_tools": executed_tools,
            "expected_tools": expected_tools,
            "tool_selection_accuracy": tool_accuracy,
            "rag_recall": rag_recall,
            "rag_mrr": rag_mrr,
            "citations_correct": citation_check,
            "error": res.get("error") if not success else None
        }

    def run_all(self, max_cases: int = None) -> dict:
        cases_to_evaluate = EVAL_DATASET[:max_cases] if max_cases else EVAL_DATASET
        print(f"Starting evaluation of {len(cases_to_evaluate)} test cases...")
        
        results = []
        for case in cases_to_evaluate:
            try:
                res = self.evaluate_test_case(case)
                results.append(res)
            except Exception as e:
                print(f"Exception during evaluation of case {case['id']}: {e}")
                results.append({
                    "id": case["id"],
                    "category": case["category"],
                    "question": case["question"],
                    "success": False,
                    "error": f"Internal Evaluator Exception: {str(e)}",
                    "tool_selection_accuracy": 0.0,
                    "rag_recall": 0.0,
                    "rag_mrr": 0.0,
                    "citations_correct": False
                })
                
        # Aggregate statistics
        total = len(results)
        successful_runs = sum(1 for r in results if r["success"])
        avg_latency = sum(r.get("latency_sec", 0.0) for r in results) / total
        avg_tool_accuracy = sum(r["tool_selection_accuracy"] for r in results) / total
        
        # RAG metrics (only for cases where RAG is expected)
        rag_cases = [r for r in results if r["category"] in ["rag", "hybrid"]]
        avg_rag_recall = sum(r["rag_recall"] for r in rag_cases) / len(rag_cases) if rag_cases else 1.0
        avg_rag_mrr = sum(r["rag_mrr"] for r in rag_cases) / len(rag_cases) if rag_cases else 1.0
        avg_citations_correct = sum(1 for r in results if r["citations_correct"]) / total
        
        report = {
            "llm_provider": type(self.provider).__name__,
            "total_cases": total,
            "successful_runs": successful_runs,
            "run_success_rate": round(successful_runs / total * 100, 2),
            "average_latency_sec": round(avg_latency, 2),
            "average_tool_selection_accuracy": round(avg_tool_accuracy * 100, 2),
            "rag_metrics": {
                "rag_cases_count": len(rag_cases),
                "recall": round(avg_rag_recall * 100, 2),
                "mrr": round(avg_rag_mrr * 100, 2)
            },
            "citations_correct_rate": round(avg_citations_correct * 100, 2),
            "detailed_results": results
        }
        
        # Save report
        out_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "data", "evaluation_report.json")
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)
            
        print("\n================ EVALUATION COMPLETED ================")
        print(f"Provider: {report['llm_provider']}")
        print(f"Success Rate: {report['run_success_rate']}% ({successful_runs}/{total})")
        print(f"Tool Selection Accuracy: {report['average_tool_selection_accuracy']}%")
        print(f"RAG Recall: {report['rag_metrics']['recall']}%")
        print(f"RAG MRR: {report['rag_metrics']['mrr']}%")
        print(f"Citations Correct Rate: {report['citations_correct_rate']}%")
        print(f"Results saved to: {out_path}")
        print("======================================================")
        
        return report

import re

if __name__ == "__main__":
    evaluator = RAGEvaluator()
    evaluator.run_all()
