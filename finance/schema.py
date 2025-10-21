"""
Canonical schema for Aetherizon Finance: standardized structure for cleaned trade and financial transaction data.
"""

FINANCE_CANONICAL_SCHEMA = {
    "transaction_id": "str",
    "timestamp": "datetime",
    "symbol": "str",
    "side": "str",
    "quantity": "float",
    "price": "float",
    "fee_amount": "float",
    "fee_currency": "str",
    "pnl_realized": "float",
    "account": "str"
}