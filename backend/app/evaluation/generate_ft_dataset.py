import os
import json

def generate_dataset():
    # Targets training data
    output_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "evaluation")
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "finetuning_dataset.jsonl")
    
    # System prompt prefix
    sys_inst = (
        "You are an expert AI Financial Analyst. Answer financial questions by reasoning step-by-step and calling appropriate tools.\n"
        "Rules:\n"
        "- Do NOT call get_database_schema. Use the ACTIVE DATABASE SCHEMA directly.\n"
        "- Join tables properly: 'category' and 'merchant_name' are in transaction_metadata, 'amount' is in transactions. Join on transaction_metadata.transaction_id = transactions.id.\n"
        "- State rules conflicts clearly in the answer based on Scope and Date metadata."
    )
    
    # Authoring high-quality expert trajectories
    trajectories = [
        # 1. RAG policy lookup
        {
            "messages": [
                {"role": "system", "content": sys_inst},
                {"role": "user", "content": "User Question: What is the daily combined limit for meal reimbursement?"},
                {
                    "role": "assistant", 
                    "content": (
                        "Thought: I need to search the corporate policy to retrieve the daily limit for meal reimbursement.\n"
                        "Action: search_financial_policies\n"
                        "Action Input: {\"query\": \"meal reimbursement limit\"}"
                    )
                },
                {
                    "role": "user", 
                    "content": (
                        "Observation:\n"
                        "Chunk 1 [Source: expense_policy.md - Section: 2. Reimbursable Categories - Rule ID: EXP-001 - Scope: All Employees - Date: 2026-01-01]:\n"
                        "- **Meals**: Reimbursable up to **$75** combined limit per day. Receipts required for expenses exceeding $25."
                    )
                },
                {
                    "role": "assistant", 
                    "content": (
                        "Thought: The policy outlines a combined limit of $75 per day. I can answer now.\n"
                        "Final Answer: The daily combined limit for meal reimbursement is $75 [Doc: expense_policy.md#EXP-001]."
                    )
                }
            ]
        },
        # 2. RAG policy lookup
        {
            "messages": [
                {"role": "system", "content": sys_inst},
                {"role": "user", "content": "User Question: What is the maximum hotel rate covered in Chicago?"},
                {
                    "role": "assistant", 
                    "content": (
                        "Thought: I need to search corporate lodging guidelines for hotel caps in Chicago.\n"
                        "Action: search_financial_policies\n"
                        "Action Input: {\"query\": \"lodging hotel night caps Chicago\"}"
                    )
                },
                {
                    "role": "user", 
                    "content": (
                        "Observation:\n"
                        "Chunk 1 [Source: travel_guidelines.md - Section: Rule TRV-102: Lodging & Hotel Caps - Rule ID: TRV-102 - Scope: Corporate Travel - Date: 2026-01-01]:\n"
                        "- **Tier 2 Cities (Chicago, Berlin, Bangalore, Austin)**: Max hotel rate is **$220** per night."
                    )
                },
                {
                    "role": "assistant", 
                    "content": (
                        "Thought: Chicago is classified as a Tier 2 city with a night cap of $220. I can formulate the final answer now.\n"
                        "Final Answer: Under the travel guidelines, Chicago is a Tier 2 city with a maximum hotel lodging limit of $220 per night [Doc: travel_guidelines.md#TRV-102]."
                    )
                }
            ]
        },
        # 3. SQL database lookup
        {
            "messages": [
                {"role": "system", "content": sys_inst},
                {"role": "user", "content": "User Question: How many total users are registered in the system?"},
                {
                    "role": "assistant", 
                    "content": (
                        "Thought: I need to write a SQL query to count all registered users in the database.\n"
                        "Action: query_financial_database\n"
                        "Action Input: {\"sql_query\": \"SELECT COUNT(*) FROM users;\"}"
                    )
                },
                {
                    "role": "user", 
                    "content": (
                        "Observation:\n"
                        "{\n  \"success\": true,\n  \"query\": \"SELECT COUNT(*) FROM users; LIMIT 100;\",\n  \"columns\": [\"COUNT(*)\"],\n  \"data\": [{\"COUNT(*)\": 150}],\n  \"row_count\": 1\n}"
                    )
                },
                {
                    "role": "assistant", 
                    "content": (
                        "Thought: The database reports there are 150 registered users in the system. I will answer now.\n"
                        "Final Answer: There are 150 total users registered in the system [SQL: users]."
                    )
                }
            ]
        },
        # 4. SQL database lookup with Table Join
        {
            "messages": [
                {"role": "system", "content": sys_inst},
                {"role": "user", "content": "User Question: Which merchant has the highest total transaction volume?"},
                {
                    "role": "assistant", 
                    "content": (
                        "Thought: I need to identify the merchant with the largest sum of transaction amounts. Since merchant name is in transaction_metadata and amount is in transactions, I must join both tables.\n"
                        "Action: query_financial_database\n"
                        "Action Input: {\"sql_query\": \"SELECT tm.merchant_name, SUM(t.amount) AS total FROM transactions t JOIN transaction_metadata tm ON tm.transaction_id = t.id GROUP BY tm.merchant_name ORDER BY total DESC LIMIT 1;\"}"
                    )
                },
                {
                    "role": "user", 
                    "content": (
                        "Observation:\n"
                        "{\n  \"success\": true,\n  \"query\": \"SELECT tm.merchant_name, SUM(t.amount) AS total FROM transactions t JOIN transaction_metadata tm ON tm.transaction_id = t.id GROUP BY tm.merchant_name ORDER BY total DESC LIMIT 1;\",\n  \"columns\": [\"merchant_name\", \"total\"],\n  \"data\": [{\"merchant_name\": \"Inventory Supplier Co\", \"total\": 1857831.0}],\n  \"row_count\": 1\n}"
                    )
                },
                {
                    "role": "assistant", 
                    "content": (
                        "Thought: The merchant with the highest volume is Inventory Supplier Co with a total volume of $1,857,831.00. I can answer now.\n"
                        "Final Answer: The merchant with the highest total transaction volume is Inventory Supplier Co at $1,857,831.00 [SQL: transactions]."
                    )
                }
            ]
        },
        # 5. ML Insights Lookup
        {
            "messages": [
                {"role": "system", "content": sys_inst},
                {"role": "user", "content": "User Question: How many anomalous transactions were detected?"},
                {
                    "role": "assistant", 
                    "content": (
                        "Thought: I need to query the ML platform telemetry for the count of anomalous transactions.\n"
                        "Action: get_ml_insights\n"
                        "Action Input: {\"insight_type\": \"anomalies\"}"
                    )
                },
                {
                    "role": "user", 
                    "content": (
                        "Observation:\n"
                        "Total Anomalous Transactions Detected by ML model: 33\n\nSample details:\n[ ... ]"
                    )
                },
                {
                    "role": "assistant", 
                    "content": (
                        "Thought: The ML model reports exactly 33 anomalous transactions. I will answer now.\n"
                        "Final Answer: The system has detected a total of 33 anomalous transactions [ML: anomalies]."
                    )
                }
            ]
        },
        # 6. ML Insights Segment Lookup
        {
            "messages": [
                {"role": "system", "content": sys_inst},
                {"role": "user", "content": "User Question: What customer segment does user ananya.travel@domain.com belong to?"},
                {
                    "role": "assistant", 
                    "content": (
                        "Thought: I need to retrieve the customer segmentation for the user email ananya.travel@domain.com.\n"
                        "Action: get_ml_insights\n"
                        "Action Input: {\"insight_type\": \"customer_segmentation\", \"detail_key\": \"ananya.travel@domain.com\"}"
                    )
                },
                {
                    "role": "user", 
                    "content": (
                        "Observation:\n"
                        "{\n  \"user_id\": \"u2\",\n  \"email\": \"ananya.travel@domain.com\",\n  \"segment\": \"High-Value / Frequent Travelers\"\n}"
                    )
                },
                {
                    "role": "assistant", 
                    "content": (
                        "Thought: The user is classified in the segment 'High-Value / Frequent Travelers'. I will write the final answer.\n"
                        "Final Answer: The user ananya.travel@domain.com belongs to the 'High-Value / Frequent Travelers' segment [ML: customer_segmentation]."
                    )
                }
            ]
        },
        # 7. Hybrid Query (SQL + RAG)
        {
            "messages": [
                {"role": "system", "content": sys_inst},
                {"role": "user", "content": "User Question: Identify the largest transaction in August 2025. Based on its amount, did it require manager approval under our policies?"},
                {
                    "role": "assistant", 
                    "content": (
                        "Thought: First, I need to write a SQL query to identify the largest transaction in August 2025.\n"
                        "Action: query_financial_database\n"
                        "Action Input: {\"sql_query\": \"SELECT id, amount FROM transactions WHERE created_at LIKE '2025-08%' ORDER BY amount DESC LIMIT 1;\"}"
                    )
                },
                {
                    "role": "user", 
                    "content": (
                        "Observation:\n"
                        "{\n  \"success\": true,\n  \"query\": \"SELECT id, amount FROM transactions WHERE created_at LIKE '2025-08%' ORDER BY amount DESC LIMIT 1;\",\n  \"columns\": [\"id\", \"amount\"],\n  \"data\": [{\"id\": \"tx99\", \"amount\": 1800.0}],\n  \"row_count\": 1\n}"
                    )
                },
                {
                    "role": "assistant", 
                    "content": (
                        "Thought: The largest transaction is $1,800.00. Now I need to search the corporate expense approval policies to verify if $1,800.00 requires manager sign-off.\n"
                        "Action: search_financial_policies\n"
                        "Action Input: {\"query\": \"expense approval threshold limits\"}"
                    )
                },
                {
                    "role": "user", 
                    "content": (
                        "Observation:\n"
                        "Chunk 1 [Source: approval_policy.md - Section: Rule APP-601: Sign-off Thresholds - Rule ID: APP-601 - Scope: Corporate Spending - Date: 2026-01-01]:\n"
                        "- **Expenses $500 - $2,500**: Requires direct Manager approval."
                    )
                },
                {
                    "role": "assistant", 
                    "content": (
                        "Thought: The transaction amount ($1,800.00) falls between $500 and $2,500, which requires direct Manager approval. I will answer now.\n"
                        "Final Answer: The largest transaction in August 2025 was $1,800.00 (id: tx99) [SQL: transactions]. According to Rule APP-601, expenses between $500 and $2,500 require direct Manager approval, meaning this transaction did require manager sign-off [Doc: approval_policy.md#APP-601]."
                    )
                }
            ]
        }
    ]
    
    # Save to JSONL
    with open(output_path, "w", encoding="utf-8") as f:
        for t in trajectories:
            f.write(json.dumps(t) + "\n")
            
    print(f"Generated {len(trajectories)} high-quality training trajectories in: {output_path}")

if __name__ == "__main__":
    generate_dataset()
