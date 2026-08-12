EVAL_DATASET = [
    # --- RAG POLICY LOOKUPS (Unstructured Knowledge) ---
    {
        "id": 1,
        "question": "What is the daily combined limit for meal reimbursement?",
        "category": "rag",
        "expected_tools": ["search_financial_policies"],
        "target_rules": ["EXP-001"],
        "target_document": "expense_policy.md"
    },
    {
        "id": 2,
        "question": "Are receipts required for all meal expenses?",
        "category": "rag",
        "expected_tools": ["search_financial_policies"],
        "target_rules": ["EXP-001"],
        "target_document": "expense_policy.md"
    },
    {
        "id": 3,
        "question": "What stipends are remote employees eligible for regarding home workspace equipment?",
        "category": "rag",
        "expected_tools": ["search_financial_policies"],
        "target_rules": ["EXP-002"],
        "target_document": "expense_policy.md"
    },
    {
        "id": 4,
        "question": "What is the limit for purchasing software subscriptions before needing head of department approval?",
        "category": "rag",
        "expected_tools": ["search_financial_policies"],
        "target_rules": ["EXP-003"],
        "target_document": "expense_policy.md"
    },
    {
        "id": 5,
        "question": "Are development infrastructure expenses exceeding $5,000 allowed without CTO approval?",
        "category": "rag",
        "expected_tools": ["search_financial_policies"],
        "target_rules": ["EXP-003", "APP-601"],
        "target_document": "expense_policy.md"
    },
    {
        "id": 6,
        "question": "What flight class is permitted for domestic corporate flights under 6 hours?",
        "category": "rag",
        "expected_tools": ["search_financial_policies"],
        "target_rules": ["TRV-101"],
        "target_document": "travel_guidelines.md"
    },
    {
        "id": 7,
        "question": "Can I book a business class ticket for an international flight?",
        "category": "rag",
        "expected_tools": ["search_financial_policies"],
        "target_rules": ["TRV-101"],
        "target_document": "travel_guidelines.md"
    },
    {
        "id": 8,
        "question": "What is the hotel night cap for Tier 1 cities like New York and Tokyo?",
        "category": "rag",
        "expected_tools": ["search_financial_policies"],
        "target_rules": ["TRV-102"],
        "target_document": "travel_guidelines.md"
    },
    {
        "id": 9,
        "question": "What is the maximum hotel rate covered in Chicago or Austin?",
        "category": "rag",
        "expected_tools": ["search_financial_policies"],
        "target_rules": ["TRV-102"],
        "target_document": "travel_guidelines.md"
    },
    {
        "id": 10,
        "question": "Are SUVs or luxury cars allowed for ground travel under the travel guidelines?",
        "category": "rag",
        "expected_tools": ["search_financial_policies"],
        "target_rules": ["TRV-103"],
        "target_document": "travel_guidelines.md"
    },
    {
        "id": 11,
        "question": "What is the standard processing fee for cross-currency transfers?",
        "category": "rag",
        "expected_tools": ["search_financial_policies"],
        "target_rules": ["POL-TXP-2026"],
        "target_document": "transaction_policy.md"
    },
    {
        "id": 12,
        "question": "What is the maximum single transaction limit for individual users?",
        "category": "rag",
        "expected_tools": ["search_financial_policies"],
        "target_rules": ["TXP-201"],
        "target_document": "transaction_policy.md"
    },
    {
        "id": 13,
        "question": "Are direct P2P transfers using unverified funds capped daily?",
        "category": "rag",
        "expected_tools": ["search_financial_policies"],
        "target_rules": ["TXP-202"],
        "target_document": "transaction_policy.md"
    },
    {
        "id": 14,
        "question": "What are the rules regarding transactions between 12:00 AM and 5:00 AM?",
        "category": "rag",
        "expected_tools": ["search_financial_policies"],
        "target_rules": ["FRD-301"],
        "target_document": "fraud_guidelines.md"
    },
    {
        "id": 15,
        "question": "How quickly must a KYC compliance review be initiated if an anomaly is flagged?",
        "category": "rag",
        "expected_tools": ["search_financial_policies"],
        "target_rules": ["POL-FRD-2026"],
        "target_document": "fraud_guidelines.md"
    },
    {
        "id": 16,
        "question": "What are the account actions based on high-risk score of 75?",
        "category": "rag",
        "expected_tools": ["search_financial_policies"],
        "target_rules": ["RSK-401"],
        "target_document": "risk_management_policy.md"
    },
    {
        "id": 17,
        "question": "Is gambling, gaming, or crypto transactions permitted?",
        "category": "rag",
        "expected_tools": ["search_financial_policies"],
        "target_rules": ["MCH-501"],
        "target_document": "merchant_policy.md"
    },
    {
        "id": 18,
        "question": "What are the sign-off thresholds for expenses under $500 vs over $10,000?",
        "category": "rag",
        "expected_tools": ["search_financial_policies"],
        "target_rules": ["APP-601"],
        "target_document": "approval_policy.md"
    },
    {
        "id": 19,
        "question": "What is the emergency override limit for the Lead Systems Architect?",
        "category": "rag",
        "expected_tools": ["search_financial_policies"],
        "target_rules": ["POL-APP-2026"],
        "target_document": "approval_policy.md"
    },
    
    # --- SQL DATABASE LOOKUPS (Structured Financial Data) ---
    {
        "id": 20,
        "question": "Who are the top 5 users by wallet balance?",
        "category": "sql",
        "expected_tools": ["query_financial_database"],
        "target_tables": ["users", "wallets"]
    },
    {
        "id": 21,
        "question": "How many total users are registered in the system?",
        "category": "sql",
        "expected_tools": ["query_financial_database"],
        "target_tables": ["users"]
    },
    {
        "id": 22,
        "question": "List the total number of transactions in status 'completed'.",
        "category": "sql",
        "expected_tools": ["query_financial_database"],
        "target_tables": ["transactions"]
    },
    {
        "id": 23,
        "question": "Which merchant has the highest total transaction volume?",
        "category": "sql",
        "expected_tools": ["query_financial_database"],
        "target_tables": ["transactions", "transaction_metadata"]
    },
    {
        "id": 24,
        "question": "What is the balance of the wallet owned by amit.landlord@domain.com?",
        "category": "sql",
        "expected_tools": ["query_financial_database"],
        "target_tables": ["users", "wallets"]
    },
    {
        "id": 25,
        "question": "List all transaction IDs in August 2025.",
        "category": "sql",
        "expected_tools": ["query_financial_database"],
        "target_tables": ["transactions"]
    },
    
    # --- ML TELEMETRY LOOKUPS (Intelligence Platform APIs) ---
    {
        "id": 26,
        "question": "Which transactions were flagged as anomalous by the ML models?",
        "category": "ml",
        "expected_tools": ["get_ml_insights"],
        "target_ml_types": ["anomalies"]
    },
    {
        "id": 27,
        "question": "What is the expected cash flow for the next 30 days?",
        "category": "ml",
        "expected_tools": ["get_ml_insights"],
        "target_ml_types": ["cashflow_forecast"]
    },
    {
        "id": 28,
        "question": "What customer segment does amit.landlord@domain.com belong to?",
        "category": "ml",
        "expected_tools": ["get_ml_insights"],
        "target_ml_types": ["customer_segmentation"]
    },
    {
        "id": 29,
        "question": "Which spending categories have the highest historical transaction volume?",
        "category": "ml",
        "expected_tools": ["get_ml_insights"],
        "target_ml_types": ["spending_analytics"]
    },
    {
        "id": 30,
        "question": "Is our ledger currently valid and audited as correct?",
        "category": "ml",
        "expected_tools": ["get_ml_insights"],
        "target_ml_types": ["ledger_audit"]
    },
    
    # --- MULTI-SOURCE HYBRID QUERIES (SQL + ML + RAG) ---
    {
        "id": 31,
        "question": "List all transactions flagged as anomalies. Do any of them violate the AM transaction rule (between 12:00 AM and 5:00 AM) defined in our fraud guidelines?",
        "category": "hybrid",
        "expected_tools": ["get_ml_insights", "search_financial_policies"],
        "target_rules": ["FRD-301"],
        "target_ml_types": ["anomalies"]
    },
    {
        "id": 32,
        "question": "Is the wallet of user amit.landlord@domain.com in a high-value customer cohort, what is its balance, and what are the rules regarding daily P2P limits for such users?",
        "category": "hybrid",
        "expected_tools": ["query_financial_database", "get_ml_insights", "search_financial_policies"],
        "target_rules": ["TXP-202"],
        "target_tables": ["users", "wallets"],
        "target_ml_types": ["customer_segmentation"]
    },
    {
        "id": 33,
        "question": "Identify the largest transaction in August 2025. Based on its amount and category, did it require manager or CTO sign-off according to our expense approval policies?",
        "category": "hybrid",
        "expected_tools": ["query_financial_database", "search_financial_policies"],
        "target_rules": ["EXP-003", "APP-601"],
        "target_tables": ["transactions", "transaction_metadata"]
    },
    {
        "id": 34,
        "question": "What is the forecasted cash outflow for the next 30 days, and what are the emergency bypass procedures if a critical system fails and requires unexpected infrastructure expenses?",
        "category": "hybrid",
        "expected_tools": ["get_ml_insights", "search_financial_policies"],
        "target_rules": ["POL-APP-2026"],
        "target_ml_types": ["cashflow_forecast"]
    },
    {
        "id": 35,
        "question": "Search for transactions exceeding $5,000 in July or August. Are there any? If so, did they follow the approval hierarchy requiring department VP or CFO approvals?",
        "category": "hybrid",
        "expected_tools": ["query_financial_database", "search_financial_policies"],
        "target_rules": ["APP-601"],
        "target_tables": ["transactions"]
    }
]
