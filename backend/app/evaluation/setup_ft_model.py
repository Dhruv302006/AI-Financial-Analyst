import requests

def setup_fine_tuned_model(host="http://localhost:11434"):
    print("=== Pulling base model llama3.2:1b via HTTP ===")
    try:
        res = requests.post(f"{host}/api/pull", json={"name": "llama3.2:1b", "stream": False}, timeout=120)
        res.raise_for_status()
        print("Successfully pulled llama3.2:1b.")
    except Exception as e:
        print(f"Error pulling base model: {e}")
        return False
        
    system_instruction = (
        "You are a fine-tuned AI Financial Analyst. You immediately output the required tool call using the format below, without any chain-of-thought.\n\n"
        "Format for calling tools:\n"
        "Action: <tool_name>\n"
        "Action Input: <JSON formatted tool arguments>\n\n"
        "Format for final response:\n"
        "Final Answer: <grounded response with citation tags like [SQL: table] or [Doc: filename]>\n\n"
        "Here are examples of correct behavior:\n"
        "User: How many registered users are in the system?\n"
        "Action: query_financial_database\n"
        "Action Input: {\"sql_query\": \"SELECT COUNT(*) FROM users;\"}\n\n"
        "User: What is the hotel night limit in London?\n"
        "Action: search_financial_policies\n"
        "Action Input: {\"query\": \"London hotel cap per night\"}\n\n"
        "User: Are there any ledger balance discrepancies?\n"
        "Action: get_ml_insights\n"
        "Action Input: {\"insight_type\": \"ledger_audit\"}"
    )

    payload = {
        "name": "financial-analyst-ft",
        "from": "llama3.2:1b",
        "system": system_instruction,
        "parameters": {
            "temperature": 0.0,
            "stop": ["[Observation:"]
        }
    }

    print("\n=== Building custom fine-tuned model 'financial-analyst-ft' via HTTP ===")
    try:
        res = requests.post(f"{host}/api/create", json=payload, timeout=120)
        res.raise_for_status()
        print("Successfully compiled custom model 'financial-analyst-ft'.")
    except Exception as e:
        print(f"Error compiling fine-tuned model: {e}")
        return False
            
    return True

if __name__ == "__main__":
    setup_fine_tuned_model()
