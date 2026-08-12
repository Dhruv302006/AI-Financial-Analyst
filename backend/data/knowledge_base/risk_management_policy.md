# Risk Management and Mitigation Policy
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
