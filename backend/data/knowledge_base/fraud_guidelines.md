# Synthetic Fraud Detection & Handling Guidelines
*Fictional Document: Created for AI RAG evaluation and simulation.*

**Document ID**: POL-FRD-2026  
**Effective Date**: January 1, 2026  
**Scope**: Risk team and compliance operations.

## 1. Suspicious Transaction Indicators
To ensure ledger integrity, transactions matching the following statistical anomalies are flagged for secondary compliance reviews:

### Rule FRD-301: Out-of-Pattern High-Value Transactions
- Any transaction exceeding **5 times ($5	imes$)** the user's trailing 30-day average transaction amount must be flagged by the anomaly system.
- Transactions initiated between **12:00 AM and 5:00 AM (local time)** that exceed $1,000 must be put on a temporary compliance hold.
- Transactions originating from multiple distinct IP addresses or cities within a 2-hour window are categorized as velocity violations.

## 2. Investigation and Escalation Procedures
- When an anomaly is flagged by the Isolation Forest model, the compliance analyst must review the user's KYC status within 24 hours.
- If fraud is suspected, the analyst must initiate a "Wallet Freeze" and escalate to the Lead Risk Officer.
- Accounts frozen due to fraud indicators can only be unfrozen after double-verification of identity.
