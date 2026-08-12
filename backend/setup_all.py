import os
import shutil
import sqlite3
import csv
import json

# Setup paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
RAW_DATA_DIR = os.path.join(DATA_DIR, "raw")
KB_DIR = os.path.join(DATA_DIR, "knowledge_base")
DB_PATH = os.path.join(DATA_DIR, "finance.db")

# External paths to look for synthetic datasets
EXTERNAL_SOURCES = [
    "c:/Users/Dhruv/OneDrive/Desktop/dataSci_project",
    "c:/Users/Dhruv/OneDrive/Desktop/wallet_project/data",
    "c:/Users/Dhruv/OneDrive/Desktop/wallet_project"
]

def make_directories():
    print("--- Creating Directory Structure ---")
    os.makedirs(RAW_DATA_DIR, exist_ok=True)
    os.makedirs(KB_DIR, exist_ok=True)
    print(f"Created: {RAW_DATA_DIR}")
    print(f"Created: {KB_DIR}")

def copy_raw_data():
    print("\n--- Locating and Copying Synthetic Data ---")
    files_to_copy = {
        "users.csv": ["users.csv"],
        "wallets.csv": ["wallets.csv"],
        "transactions.csv": ["transactions.csv"],
        "transaction_metadata.csv": ["transaction_metadata.csv"],
        "ledger_entries.csv": ["ledger_entries.csv.csv", "ledger_entries.csv"],
        "analytics_summary.json": ["data/analytics_summary.json", "analytics_summary.json"]
    }
    
    copied_count = 0
    for dest_name, src_alternatives in files_to_copy.items():
        found = False
        for ext_dir in EXTERNAL_SOURCES:
            for alt in src_alternatives:
                src_path = os.path.join(ext_dir, alt)
                if os.path.exists(src_path):
                    dest_path = os.path.join(RAW_DATA_DIR, dest_name)
                    shutil.copy2(src_path, dest_path)
                    print(f"Copied {alt} from {ext_dir} -> {dest_path}")
                    found = True
                    copied_count += 1
                    break
            if found:
                break
        if not found:
            print(f"WARNING: Could not locate source file for {dest_name} in external directories.")
            
    print(f"Data copy complete. Copied {copied_count}/{len(files_to_copy)} files.")

def build_sqlite_db():
    print("\n--- Generating SQLite Database ---")
    if os.path.exists(DB_PATH):
        print(f"Removing existing database at {DB_PATH}")
        os.remove(DB_PATH)
        
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # 1. Create tables
    print("Creating tables...")
    cursor.execute("""
        CREATE TABLE users (
            id TEXT PRIMARY KEY,
            email TEXT NOT NULL,
            password_hash TEXT,
            role TEXT,
            created_at TEXT,
            updated_at TEXT
        );
    """)
    
    cursor.execute("""
        CREATE TABLE wallets (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            currency TEXT,
            balance REAL,
            status TEXT,
            created_at TEXT,
            updated_at TEXT,
            FOREIGN KEY(user_id) REFERENCES users(id)
        );
    """)
    
    cursor.execute("""
        CREATE TABLE transactions (
            id TEXT PRIMARY KEY,
            idempotency_key TEXT,
            source_wallet_id TEXT,
            destination_wallet_id TEXT,
            amount REAL,
            currency TEXT,
            status TEXT,
            error_reason TEXT,
            created_at TEXT,
            updated_at TEXT
        );
    """)
    
    cursor.execute("""
        CREATE TABLE transaction_metadata (
            transaction_id TEXT PRIMARY KEY,
            category TEXT,
            merchant_name TEXT,
            payment_method TEXT,
            city TEXT,
            device_type TEXT,
            ip_address TEXT,
            location_lat REAL,
            location_lng REAL,
            FOREIGN KEY(transaction_id) REFERENCES transactions(id)
        );
    """)
    
    cursor.execute("""
        CREATE TABLE ledger_entries (
            transaction_id TEXT,
            wallet_id TEXT,
            entry_type TEXT,
            amount REAL,
            balance_after REAL,
            created_at TEXT,
            FOREIGN KEY(transaction_id) REFERENCES transactions(id),
            FOREIGN KEY(wallet_id) REFERENCES wallets(id)
        );
    """)
    
    # Helper to insert csv rows
    def load_csv_to_table(filename, table_name, columns_count):
        csv_path = os.path.join(RAW_DATA_DIR, filename)
        if not os.path.exists(csv_path):
            print(f"Skipping loading of {table_name} - {filename} not found.")
            return 0
            
        with open(csv_path, "r", encoding="utf-8") as f:
            reader = csv.reader(f)
            header = next(reader) # Skip header
            
            rows = []
            for row in reader:
                # Pad row with None if it's shorter than expected columns
                if len(row) < columns_count:
                    row = row + [None] * (columns_count - len(row))
                # Truncate row if it's longer than expected columns
                row = row[:columns_count]
                rows.append(row)
                
            placeholders = ",".join(["?"] * columns_count)
            cursor.executemany(f"INSERT INTO {table_name} VALUES ({placeholders})", rows)
            conn.commit()
            print(f"Loaded {len(rows)} records into table '{table_name}'")
            return len(rows)

    # 2. Populate tables
    load_csv_to_table("users.csv", "users", 6)
    load_csv_to_table("wallets.csv", "wallets", 7)
    load_csv_to_table("transactions.csv", "transactions", 10)
    load_csv_to_table("transaction_metadata.csv", "transaction_metadata", 9)
    load_csv_to_table("ledger_entries.csv", "ledger_entries", 6)
    
    # 3. Create Indexes
    print("Creating database indexes...")
    indexes = [
        "CREATE INDEX idx_users_role ON users(role);",
        "CREATE INDEX idx_wallets_user ON wallets(user_id);",
        "CREATE INDEX idx_transactions_src ON transactions(source_wallet_id);",
        "CREATE INDEX idx_transactions_dest ON transactions(destination_wallet_id);",
        "CREATE INDEX idx_transactions_created ON transactions(created_at);",
        "CREATE INDEX idx_metadata_category ON transaction_metadata(category);",
        "CREATE INDEX idx_metadata_merchant ON transaction_metadata(merchant_name);",
        "CREATE INDEX idx_ledger_wallet ON ledger_entries(wallet_id);",
        "CREATE INDEX idx_ledger_tx ON ledger_entries(transaction_id);"
    ]
    for idx in indexes:
        cursor.execute(idx)
    conn.commit()
    conn.close()
    print("SQLite database indexing completed successfully.")

def generate_synthetic_policies():
    print("\n--- Generating Synthetic Policy Documents for RAG ---")
    
    policies = {
        "expense_policy.md": """# Global Corporate Expense Policy
*Fictional Document: Created for AI RAG evaluation and simulation.*

**Document ID**: POL-EXP-2026  
**Effective Date**: January 1, 2026  
**Scope**: All corporate employees and contractors.

## 1. General Guidelines
All business expenses must be reasonable, necessary, and directly related to corporate activities. Employees must submit claims within 30 days of incurring the expense.

## 2. Expense Category Allowances & Limits
Different limits apply depending on the classification of the expense.

### Rule EXP-001: Meal Reimbursement Limits
- **Breakfast**: Up to $25 per day.
- **Lunch**: Up to $35 per day.
- **Dinner**: Up to $75 per day.
- **Daily Combined Cap**: Total food expense cannot exceed $120 per day. Receipts are mandatory for any individual meal exceeding $25.

### Rule EXP-002: Technology & Workspace Equipment
- Remote employees are eligible for an annual home-office stipend of up to $1,000 for ergonomic chairs, desks, or monitors.
- Peripherals (keyboards, mice, webcams) are covered up to $250.
- Infrastructure expenses (servers, software licenses, development tools) are NOT covered by the general office allowance and must follow Rule EXP-003.

### Rule EXP-003: Infrastructure & Dev Spending Limits
- General development and sandbox cloud budgets are capped at $500 per month per developer.
- Any development tool, server setup, or SaaS license purchase exceeding **$5,000** is classified as a Capital Expense (CapEx) and requires explicit written authorization from the Chief Technology Officer (CTO).
- Purchasing software subscriptions exceeding $500/month requires approval from the Department Head.

## 3. Prohibited Expenses
The company will not reimburse expenses for:
- Personal upgrades (flight class, luxury hotel rooms).
- Alcohol or entertainment expenses unless pre-approved for client client engagement.
- Traffic violations, parking tickets, or vehicle towing fees.
""",

        "travel_guidelines.md": """# Corporate Travel Guidelines
*Fictional Document: Created for AI RAG evaluation and simulation.*

**Document ID**: POL-TRV-2026  
**Effective Date**: January 1, 2026  
**Scope**: All employees traveling on official business.

## 1. Travel Booking Requirements
All corporate travel must be booked through the company's designated travel portal at least 14 days in advance for domestic travel and 21 days in advance for international travel.

## 2. Transport Rules & Travel Class

### Rule TRV-101: Flight Bookings
- **Domestic Flights**: Employees must book Economy class for all domestic flights under 6 hours.
- **International Flights**: Premium Economy is permitted for flights exceeding 6 hours. Business Class is strictly prohibited unless authorized in writing by the Chief Financial Officer (CFO) for executive-level travel.

### Rule TRV-102: Lodging & Hotel Caps
Hotel limits are based on city tiers to ensure cost-efficiency:
- **Tier 1 Cities (New York, London, Tokyo, San Francisco)**: Max hotel rate is **$350** per night.
- **Tier 2 Cities (Chicago, Berlin, Bangalore, Austin)**: Max hotel rate is **$220** per night.
- **Tier 3 Cities (All other locations)**: Max hotel rate is **$150** per night.
- Any exception must be filed as an Out-of-Policy Travel Request and requires Department Head approval before booking.

### Rule TRV-103: Ground Transport & Rental Cars
- Public transportation or ridesharing (Uber, Lyft) should be used whenever feasible.
- Uber Comfort or equivalent is permitted. Uber Black or luxury rides are strictly prohibited unless traveling with clients.
- Rental cars must be compact or intermediate class. Luxury cars and SUVs are not allowed unless more than three employees are traveling together.
""",

        "transaction_policy.md": """# Transaction Settlement & Processing Policy
*Fictional Document: Created for AI RAG evaluation and simulation.*

**Document ID**: POL-TXP-2026  
**Effective Date**: January 1, 2026  
**Scope**: Ledger settlements and wallet transaction rules.

## 1. Wallet Balances & Currency Standards
- Active wallets on the platform support USD, EUR, GBP, and INR.
- Cross-currency transfers will incur a standard processing fee of 1.5% matching the mid-market exchange rate.
- Wallets must maintain a minimum balance of 0. Negative balances are strictly prohibited and will trigger an automatic account hold.

## 2. Settlement Limits

### Rule TXP-201: Maximum Transaction Limits
- The maximum single transaction limit for individual users is **$10,000** (or equivalent currency).
- Merchant accounts are permitted single transactions up to **$100,000**.
- Any transfer exceeding these limits will be auto-blocked by the ledger engine and flag an `ERROR_LIMIT_EXCEEDED` error code.

### Rule TXP-202: Payment Method Restrictions
- High-value wallet-to-wallet transfers must be backed by a verified credit card or linked bank account.
- Direct P2P transfers using unverified funds are limited to $500 per day.
- Gift cards or rewards points cannot be settled into fiat currencies.
""",

        "fraud_guidelines.md": """# Synthetic Fraud Detection & Handling Guidelines
*Fictional Document: Created for AI RAG evaluation and simulation.*

**Document ID**: POL-FRD-2026  
**Effective Date**: January 1, 2026  
**Scope**: Risk team and compliance operations.

## 1. Suspicious Transaction Indicators
To ensure ledger integrity, transactions matching the following statistical anomalies are flagged for secondary compliance reviews:

### Rule FRD-301: Out-of-Pattern High-Value Transactions
- Any transaction exceeding **5 times ($5\times$)** the user's trailing 30-day average transaction amount must be flagged by the anomaly system.
- Transactions initiated between **12:00 AM and 5:00 AM (local time)** that exceed $1,000 must be put on a temporary compliance hold.
- Transactions originating from multiple distinct IP addresses or cities within a 2-hour window are categorized as velocity violations.

## 2. Investigation and Escalation Procedures
- When an anomaly is flagged by the Isolation Forest model, the compliance analyst must review the user's KYC status within 24 hours.
- If fraud is suspected, the analyst must initiate a "Wallet Freeze" and escalate to the Lead Risk Officer.
- Accounts frozen due to fraud indicators can only be unfrozen after double-verification of identity.
""",

        "risk_management_policy.md": """# Risk Management and Mitigation Policy
*Fictional Document: Created for AI RAG evaluation and simulation.*

**Document ID**: POL-RSK-2026  
**Effective Date**: January 1, 2026  
**Scope**: Compliance and overall platform stability.

## 1. Risk Scoring Thresholds
Users are assigned a dynamic Risk Score (1-100) based on their segment history, frequency of anomalies, and payment types.

### Rule RSK-401: Account Actions Based on Risk Score
- **Low Risk (Score < 30)**: Standard operating limits. Allowed to process high-throughput transfers.
- **Medium Risk (Score 30-70)**: Subject to random audits. Multi-factor authentication is mandatory for transfers above $2,000.
- **High Risk (Score > 70)**: Immediate transaction holds. P2P transfers are disabled. The user's account is limited to merchant payouts only.

## 2. Platform Monitoring Requirements
- The Compliance Auditor must run a ledger audit weekly to check matching credit-debit balance changes.
- If any balance drift exceeds $0.01, the entire system must undergo database integrity validation.
""",

        "merchant_policy.md": """# Merchant Category and Compliance Policy
*Fictional Document: Created for AI RAG evaluation and simulation.*

**Document ID**: POL-MCH-2026  
**Effective Date**: January 1, 2026  
**Scope**: Merchant relationships and transaction billing.

## 1. Permitted Merchant Categories
Corporate accounts are restricted to transacting with approved Merchant Category Codes (MCCs).

### Rule MCH-501: Restricted Merchants & Industries
- Transaction attempts at merchants classified as Gambling, Gaming, or Crypto Exchanges are strictly blocked.
- P2P transfers to unverified merchant accounts are capped at $1,000 per month.
- Merchant transaction processing fees are structured by volume:
  - **Tier A (Monthly Vol > $100k)**: 1.2% + $0.10 per transaction.
  - **Tier B (Monthly Vol $10k - $100k)**: 1.8% + $0.15 per transaction.
  - **Tier C (Monthly Vol < $10k)**: 2.5% + $0.20 per transaction.
""",

        "approval_policy.md": """# Delegation of Authority and Approval Policy
*Fictional Document: Created for AI RAG evaluation and simulation.*

**Document ID**: POL-APP-2026  
**Effective Date**: January 1, 2026  
**Scope**: Spending approvals and emergency overrides.

## 1. Expense and Ledger Approvals
All expenses and transfers exceeding standard limits must follow the authorized sign-off hierarchy.

### Rule APP-601: Sign-off Thresholds
- **Expenses under $500**: Automated approval (system-verified against policy rules).
- **Expenses $500 - $2,500**: Requires direct Manager approval.
- **Expenses $2,500 - $10,000**: Requires Department Head / Vice President approval.
- **Expenses exceeding $10,000**: Requires Chief Financial Officer (CFO) or Chief Executive Officer (CEO) sign-off.
- **Infrastructure expenses exceeding $5,000**: Requires CTO approval (Rule EXP-003).

## 2. Emergency Override Procedures
- In critical system failure events, the Lead Systems Architect is authorized to bypass standard approvals for infrastructure items up to $20,000.
- Emergency bypasses must be documented and submitted to the CFO within 48 hours.
"""
    }

    for name, content in policies.items():
        file_path = os.path.join(KB_DIR, name)
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"Generated synthetic policy document: {file_path}")
        
    print("Mock policy documents generation completed successfully.")

def verify_setup():
    print("\n--- Verifying Data Ingestion ---")
    if not os.path.exists(DB_PATH):
        print("ERROR: Database file does not exist!")
        return
        
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    tables = ["users", "wallets", "transactions", "transaction_metadata", "ledger_entries"]
    for t in tables:
        try:
            cursor.execute(f"SELECT COUNT(*) FROM {t}")
            cnt = cursor.fetchone()[0]
            print(f"Table '{t}': {cnt} rows found.")
        except Exception as e:
            print(f"ERROR reading table '{t}': {e}")
            
    conn.close()
    
    kb_files = os.listdir(KB_DIR)
    print(f"Knowledge Base: {len(kb_files)} policy documents found in {KB_DIR}.")

if __name__ == "__main__":
    make_directories()
    copy_raw_data()
    build_sqlite_db()
    generate_synthetic_policies()
    verify_setup()
    print("\nPhase 1: Project Setup and Data Import Completed Successfully!")
