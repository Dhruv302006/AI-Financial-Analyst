import os
import json

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JSON_PATH = os.path.join(BASE_DIR, "data", "raw", "analytics_summary.json")

class MLAnalyticsService:
    def __init__(self, json_path: str = JSON_PATH):
        self.json_path = json_path
        self._data = None
        self.load_data()

    def load_data(self):
        """Loads or reloads the compiled JSON file."""
        if not os.path.exists(self.json_path):
            self._data = {}
            print(f"WARNING: Analytics summary file not found at {self.json_path}")
            return
            
        try:
            with open(self.json_path, "r", encoding="utf-8") as f:
                self._data = json.load(f)
        except Exception as e:
            self._data = {}
            print(f"ERROR: Failed to load analytics summary: {e}")

    @property
    def data(self):
        if self._data is None:
            self.load_data()
        return self._data

    def get_ledger_audit_status(self) -> dict:
        """Returns ledger consistency checks."""
        return self.data.get("ledger_health", {"valid": False, "error": "Audit data unavailable"})

    def get_kpis(self) -> dict:
        """Returns top level KPIs."""
        return self.data.get("kpis", {})

    def get_spending_categories(self) -> dict:
        """Returns aggregates of spending by category and recent month-over-month trends."""
        raw = self.data.get("spending_analytics", {})
        summary = raw.get("category_summary", [])
        raw_mom = raw.get("category_mom", {})
        
        # Keep only the last 3 months to prevent context window bloat for 8B models
        recent_mom = {}
        for category, mom_data in raw_mom.items():
            sorted_months = sorted(mom_data.keys())
            recent_months = sorted_months[-3:] if len(sorted_months) >= 3 else sorted_months
            recent_mom[category] = {m: mom_data[m] for m in recent_months}
            
        return {
            "category_summary": summary,
            "category_mom_recent": recent_mom
        }

    def get_anomalies_list(self) -> list:
        """Returns list of flagged anomalous transactions."""
        return self.data.get("anomalies", [])

    def get_anomaly_count(self) -> int:
        """Returns the number of anomalous transactions."""
        return len(self.get_anomalies_list())

    def get_cashflow_forecast(self) -> list:
        """Returns 30 days of daily cash outflow predictions."""
        return self.data.get("forecasting", {}).get("forecast", [])

    def get_forecasting_history(self) -> list:
        """Returns historical cash outflow data for comparison."""
        return self.data.get("forecasting", {}).get("history", [])

    def get_customer_segment(self, search_key: str) -> dict:
        """
        Looks up a user by user_id or email, returning their segmentation information.
        """
        stats = self.data.get("customer_analytics", {}).get("customer_stats", [])
        search_key_lower = search_key.lower().strip()
        
        for item in stats:
            if item.get("user_id") == search_key or item.get("email", "").lower().strip() == search_key_lower:
                return {
                    "user_id": item.get("user_id"),
                    "email": item.get("email"),
                    "balance": item.get("balance"),
                    "total_spent": item.get("total_spent"),
                    "total_received": item.get("total_received"),
                    "tx_out_count": item.get("tx_out_count"),
                    "tx_in_count": item.get("tx_in_count"),
                    "last_active": item.get("last_active"),
                    "segment": item.get("segment")
                }
        return {"error": f"Customer '{search_key}' not found in segmentation metrics."}

    def get_merchant_analysis(self) -> dict:
        """Returns summaries of merchant categories and volumes."""
        return self.data.get("merchant_analytics", {})

    def get_ai_insights(self) -> list:
        """Returns the pre-generated AI natural language summaries."""
        return self.data.get("ai_insights", [])

if __name__ == "__main__":
    # Self-test code
    ml = MLAnalyticsService()
    print("Testing ML service load...")
    print("KPIs:", ml.get_kpis())
    print("Anomaly Count:", ml.get_anomaly_count())
    print("First 2 Forecast Days:", ml.get_cashflow_forecast()[:2])
    print("Merchant Categories:", list(ml.get_merchant_analysis().keys()))
    print("Mock Segment lookup:", ml.get_customer_segment("amit.landlord@domain.com"))
