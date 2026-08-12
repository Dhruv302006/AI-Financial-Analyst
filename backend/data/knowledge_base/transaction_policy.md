# Transaction Settlement & Processing Policy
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
