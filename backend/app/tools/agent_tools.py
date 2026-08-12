from typing import Dict, Any, List

# Define the JSON Schema description for the tools, 
# which the LLM can use to understand what parameters they accept.

SQL_TOOL_SCHEMA = {
    "name": "query_financial_database",
    "description": (
        "Executes a read-only SQL query on the SQLite database containing financial transaction tables. "
        "Allowed tables are: 'users', 'wallets', 'transactions', 'transaction_metadata', and 'ledger_entries'. "
        "ONLY select queries are allowed. You must use this tool to answer precise numerical or relational "
        "questions about transactions, user accounts, balances, or categories."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "sql_query": {
                "type": "string",
                "description": "The read-only SELECT query to execute. Must be valid SQLite syntax."
            }
        },
        "required": ["sql_query"]
    }
}

ML_TOOL_SCHEMA = {
    "name": "get_ml_insights",
    "description": (
        "Retrieves pre-computed analytics summaries and forecasts from the Financial Intelligence Platform. "
        "Do NOT use this tool for general compliance rules, risk policies, threshold guidelines, or account actions (e.g., actions based on risk scores) — those are found in corporate policy files and require search_financial_policies. "
        "This tool supports: "
        "1. 'anomalies' - Lists suspicious transactions flagged by the Isolation Forest model. "
        "2. 'cashflow_forecast' - Returns 30-day predicted cash outflow forecasting. "
        "3. 'customer_segmentation' - Returns customer RFM segments. You can specify a user's email or user_id "
        "in the 'detail_key' parameter to look up a specific user's cohort. "
        "4. 'spending_analytics' - Retrieves aggregates of transaction volumes by category. "
        "5. 'ledger_audit' - Retrieves double-entry consistency reports and balance discrepancies."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "insight_type": {
                "type": "string",
                "enum": ["anomalies", "cashflow_forecast", "customer_segmentation", "spending_analytics", "ledger_audit"],
                "description": "The type of ML analytics to retrieve."
            },
            "detail_key": {
                "type": "string",
                "description": "Optional search term (user email or wallet/user ID) specifically for 'customer_segmentation' lookups."
            }
        },
        "required": ["insight_type"]
    }
}

RAG_TOOL_SCHEMA = {
    "name": "search_financial_policies",
    "description": (
        "Searches the corporate RAG knowledge base for expense limits, travel allowances, risk protocols, "
        "fraud guidelines, merchant restrictions, and general approval thresholds (e.g., policy actions or rules based on risk scores). "
        "Use this tool when questions ask about rules, policy procedures, guidelines, thresholds, limits, or action guidelines. "
        "Returns relevant paragraphs from the policy documents with their source metadata (filename, rule ID, effective date) for citations."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "The natural language query or keyword term to search in the policy documents."
            }
        },
        "required": ["query"]
    }
}

SCHEMA_TOOL_SCHEMA = {
    "name": "get_database_schema",
    "description": (
        "Returns the database schema of the financial database, including table names, columns, "
        "column types, primary keys, and foreign keys. Use this tool BEFORE generating any SQL "
        "queries with 'query_financial_database' to ensure you query correct, existing columns and tables."
    ),
    "parameters": {
        "type": "object",
        "properties": {}
    }
}

ALL_TOOLS_SCHEMAS = [SQL_TOOL_SCHEMA, ML_TOOL_SCHEMA, RAG_TOOL_SCHEMA]
