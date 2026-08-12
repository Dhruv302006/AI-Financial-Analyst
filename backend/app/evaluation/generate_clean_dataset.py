import os
import json

def generate_clean_dataset():
    output_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "evaluation")
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "finetuning_dataset_clean.jsonl")
    
    # Authoring high-quality expert trajectories using standard tool calling format
    trajectories = [
        # 1. RAG-only (Meals)
        {
            "messages": [
                {"role": "user", "content": "What is the daily combined limit for meal reimbursement?"},
                {
                    "role": "assistant",
                    "tool_call": {
                        "name": "search_financial_policies",
                        "arguments": {"query": "meal reimbursement daily limit"}
                    }
                },
                {
                    "role": "tool",
                    "content": "Chunk 1 [Source: expense_policy.md - Section: 2. Reimbursable Categories - Rule ID: EXP-001 - Scope: All Employees - Date: 2026-01-01]:\n- Meals: Reimbursable up to $75 combined limit per day."
                },
                {
                    "role": "assistant",
                    "content": "The daily combined limit for meal reimbursement is $75 per day [Doc: expense_policy.md#EXP-001]."
                }
            ]
        },
        # 2. RAG-only (Hotel)
        {
            "messages": [
                {"role": "user", "content": "What is the maximum hotel rate covered per night in Chicago?"},
                {
                    "role": "assistant",
                    "tool_call": {
                        "name": "search_financial_policies",
                        "arguments": {"query": "Chicago hotel night cap rate"}
                    }
                },
                {
                    "role": "tool",
                    "content": "Chunk 1 [Source: travel_guidelines.md - Section: Rule TRV-102: Lodging & Hotel Caps - Rule ID: TRV-102 - Scope: Corporate - Date: 2026-01-01]:\n- Tier 2 Cities (Chicago, Austin, Bangalore): Max hotel rate is $220 per night."
                },
                {
                    "role": "assistant",
                    "content": "The maximum hotel rate covered per night in Chicago is $220 [Doc: travel_guidelines.md#TRV-102]."
                }
            ]
        },
        # 3. SQL-only (Count)
        {
            "messages": [
                {"role": "user", "content": "How many users are registered in our ledger system?"},
                {
                    "role": "assistant",
                    "tool_call": {
                        "name": "query_financial_database",
                        "arguments": {"sql_query": "SELECT COUNT(*) FROM users;"}
                    }
                },
                {
                    "role": "tool",
                    "content": "{\"success\": true, \"query\": \"SELECT COUNT(*) FROM users;\", \"columns\": [\"COUNT(*)\"], \"data\": [{\"COUNT(*)\": 20}], \"row_count\": 1}"
                },
                {
                    "role": "assistant",
                    "content": "There are 20 users registered in the ledger system [SQL: users]."
                }
            ]
        },
        # 4. SQL-only (Top Balance)
        {
            "messages": [
                {"role": "user", "content": "Who are the top 3 users by wallet balance?"},
                {
                    "role": "assistant",
                    "tool_call": {
                        "name": "query_financial_database",
                        "arguments": {"sql_query": "SELECT u.email, w.balance FROM users u JOIN wallets w ON w.user_id = u.id ORDER BY w.balance DESC LIMIT 3;"}
                    }
                },
                {
                    "role": "tool",
                    "content": "{\"success\": true, \"columns\": [\"email\", \"balance\"], \"data\": [{\"email\": \"amit.landlord@domain.com\", \"balance\": 685000.0}, {\"email\": \"sarah.treasury@domain.com\", \"balance\": 520000.0}, {\"email\": \"john.ops@domain.com\", \"balance\": 450000.0}], \"row_count\": 3}"
                },
                {
                    "role": "assistant",
                    "content": "The top 3 users by wallet balance are:\n1. amit.landlord@domain.com ($685,000.00)\n2. sarah.treasury@domain.com ($520,000.00)\n3. john.ops@domain.com ($450,000.00) [SQL: wallets, users]."
                }
            ]
        },
        # 5. ML-only (Anomalies)
        {
            "messages": [
                {"role": "user", "content": "How many anomalous transactions were flagged by our model?"},
                {
                    "role": "assistant",
                    "tool_call": {
                        "name": "get_ml_insights",
                        "arguments": {"insight_type": "anomalies"}
                    }
                },
                {
                    "role": "tool",
                    "content": "Total Anomalous Transactions Detected by ML model: 33\n\nSample details:\n[...]"
                },
                {
                    "role": "assistant",
                    "content": "A total of 33 anomalous transactions were flagged by the ML model [ML: anomalies]."
                }
            ]
        },
        # 6. ML-only (Customer Segment)
        {
            "messages": [
                {"role": "user", "content": "What customer segment does user ananya.travel@domain.com belong to?"},
                {
                    "role": "assistant",
                    "tool_call": {
                        "name": "get_ml_insights",
                        "arguments": {"insight_type": "customer_segmentation", "detail_key": "ananya.travel@domain.com"}
                    }
                },
                {
                    "role": "tool",
                    "content": "{\"email\": \"ananya.travel@domain.com\", \"segment\": \"High-Value / Frequent Travelers\"}"
                },
                {
                    "role": "assistant",
                    "content": "The user ananya.travel@domain.com belongs to the 'High-Value / Frequent Travelers' customer segment [ML: customer_segmentation]."
                }
            ]
        },
        # 7. SQL + ML (Anomalous Balance)
        {
            "messages": [
                {"role": "user", "content": "What is the wallet balance of the user with the highest anomaly score?"},
                {
                    "role": "assistant",
                    "tool_call": {
                        "name": "get_ml_insights",
                        "arguments": {"insight_type": "anomalies"}
                    }
                },
                {
                    "role": "tool",
                    "content": "Total Anomalous Transactions Detected by ML model: 33\n\nSample details:\n[\n  {\n    \"user_email\": \"ananya.travel@domain.com\",\n    \"anomaly_score\": -0.0748\n  }\n]"
                },
                {
                    "role": "assistant",
                    "tool_call": {
                        "name": "query_financial_database",
                        "arguments": {"sql_query": "SELECT balance FROM wallets WHERE user_id = (SELECT id FROM users WHERE email = 'ananya.travel@domain.com');"}
                    }
                },
                {
                    "role": "tool",
                    "content": "{\"success\": true, \"data\": [{\"balance\": 8500.0}], \"row_count\": 1}"
                },
                {
                    "role": "assistant",
                    "content": "The user with the highest anomaly score is ananya.travel@domain.com [ML: anomalies]. Her wallet balance is $8,500.00 [SQL: wallets]."
                }
            ]
        },
        # 8. SQL + RAG (August Transaction signoff audit)
        {
            "messages": [
                {"role": "user", "content": "Find the details of the largest transaction in August 2025 and check if it required manager sign-off."},
                {
                    "role": "assistant",
                    "tool_call": {
                        "name": "query_financial_database",
                        "arguments": {"sql_query": "SELECT id, amount FROM transactions WHERE created_at LIKE '2025-08%' ORDER BY amount DESC LIMIT 1;"}
                    }
                },
                {
                    "role": "tool",
                    "content": "{\"success\": true, \"data\": [{\"id\": \"tx-aug-1\", \"amount\": 1800.0}], \"row_count\": 1}"
                },
                {
                    "role": "assistant",
                    "tool_call": {
                        "name": "search_financial_policies",
                        "arguments": {"query": "expense sign-off threshold limits"}
                    }
                },
                {
                    "role": "tool",
                    "content": "Chunk 1 [Source: approval_policy.md - Section: Rule APP-601: Sign-off Thresholds - Rule ID: APP-601 - Scope: Corporate - Date: 2026-01-01]:\n- **Expenses $500 - $2,500**: Requires direct Manager approval."
                },
                {
                    "role": "assistant",
                    "content": "The largest transaction in August 2025 was $1,800.00 (ID: tx-aug-1) [SQL: transactions]. According to corporate policy APP-601, expenses between $500 and $2,500 require direct Manager approval, meaning this transaction required manager sign-off [Doc: approval_policy.md#APP-601]."
                }
            ]
        },
        # 9. ML + RAG (Anomalies SLA rules)
        {
            "messages": [
                {"role": "user", "content": "How many anomalous transactions were flagged, and how quickly must a compliance review be initiated?"},
                {
                    "role": "assistant",
                    "tool_call": {
                        "name": "get_ml_insights",
                        "arguments": {"insight_type": "anomalies"}
                    }
                },
                {
                    "role": "tool",
                    "content": "Total Anomalous Transactions Detected by ML model: 33"
                },
                {
                    "role": "assistant",
                    "tool_call": {
                        "name": "search_financial_policies",
                        "arguments": {"query": "KYC compliance review SLA timeline"}
                    }
                },
                {
                    "role": "tool",
                    "content": "Chunk 1 [Source: fraud_guidelines.md - Section: Rule FRD-302 - Scope: Compliance - Date: 2026-01-01]:\n- A compliance review must be initiated within 24 hours of an anomaly flag."
                },
                {
                    "role": "assistant",
                    "content": "A total of 33 anomalous transactions were flagged [ML: anomalies]. Under corporate guidelines, a KYC compliance review must be initiated within 24 hours of an anomaly flag [Doc: fraud_guidelines.md#FRD-302]."
                }
            ]
        },
        # 10. SQL + ML + RAG (Largest July transaction policy check)
        {
            "messages": [
                {"role": "user", "content": "Identify the largest spending transaction in July 2026, find its category, and verify if it followed the sign-off threshold limit."},
                {
                    "role": "assistant",
                    "tool_call": {
                        "name": "query_financial_database",
                        "arguments": {"sql_query": "SELECT t.id, t.amount, tm.category FROM transactions t JOIN transaction_metadata tm ON tm.transaction_id = t.id WHERE t.created_at LIKE '2026-07%' ORDER BY t.amount DESC LIMIT 1;"}
                    }
                },
                {
                    "role": "tool",
                    "content": "{\"success\": true, \"data\": [{\"id\": \"tx-july-9\", \"amount\": 61614.0, \"category\": \"Business Expense\"}], \"row_count\": 1}"
                },
                {
                    "role": "assistant",
                    "tool_call": {
                        "name": "search_financial_policies",
                        "arguments": {"query": "business expense sign-off thresholds"}
                    }
                },
                {
                    "role": "tool",
                    "content": "Chunk 1 [Source: approval_policy.md - Section: Rule APP-601: Sign-off Thresholds - Rule ID: APP-601 - Scope: Corporate - Date: 2026-01-01]:\n- Expenses exceeding $10,000 require Chief Financial Officer (CFO) or Chief Executive Officer (CEO) sign-off."
                },
                {
                    "role": "assistant",
                    "content": "The largest transaction in July 2026 was a Business Expense of $61,614.00 (ID: tx-july-9) [SQL: transactions]. Under corporate policy Rule APP-601, business expenses exceeding $10,000 require CFO or CEO sign-off, which means this transaction required CFO/CEO sign-off [Doc: approval_policy.md#APP-601]."
                }
            ]
        }
    ]
    
    with open(output_path, "w", encoding="utf-8") as f:
        for t in trajectories:
            f.write(json.dumps(t) + "\n")
            
    print(f"Generated {len(trajectories)} clean expert trajectories in: {output_path}")

if __name__ == "__main__":
    generate_clean_dataset()
