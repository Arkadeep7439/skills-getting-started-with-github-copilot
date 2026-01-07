"""Simple banking management system core classes.

Classes:
- Customer
- Account
- Transaction
- Bank

This module implements in-memory storage; persistence (SQLite) will be added later.
"""
from __future__ import annotations

import uuid
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_UP
from typing import Dict, List, Optional


def _now():
    # use timezone-aware UTC timestamps
    return datetime.now(timezone.utc)


class BankingError(Exception):
    pass


class AccountNotFoundError(BankingError):
    pass


class InsufficientFundsError(BankingError):
    pass


@dataclass
class Customer:
    name: str
    email: str
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    created_at: datetime = field(default_factory=_now)


@dataclass
class Transaction:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    from_account: Optional[str] = None
    to_account: Optional[str] = None
    amount: Decimal = Decimal('0.00')
    type: str = ""
    timestamp: datetime = field(default_factory=_now)


@dataclass
class Account:
    customer_id: str
    account_type: str = "checking"
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    balance: Decimal = field(default_factory=lambda: Decimal('0.00'))
    created_at: datetime = field(default_factory=_now)

    def deposit(self, amount: Decimal) -> Transaction:
        if amount <= 0:
            raise ValueError("Deposit amount must be positive")
        self.balance = (self.balance + amount).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        return Transaction(from_account=None, to_account=self.id, amount=amount, type="deposit")

    def withdraw(self, amount: Decimal) -> Transaction:
        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive")
        if self.balance < amount:
            raise InsufficientFundsError(f"Account {self.id} has insufficient funds")
        self.balance = (self.balance - amount).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        return Transaction(from_account=self.id, to_account=None, amount=amount, type="withdraw")


class Bank:
    """In-memory bank managing customers, accounts, and transactions."""

    def __init__(self):
        self.customers: Dict[str, Customer] = {}
        self.accounts: Dict[str, Account] = {}
        self.transactions: List[Transaction] = []

    # Customer operations
    def create_customer(self, name: str, email: str) -> Customer:
        cust = Customer(name=name, email=email)
        self.customers[cust.id] = cust
        return cust

    def get_customer(self, customer_id: str) -> Customer:
        try:
            return self.customers[customer_id]
        except KeyError:
            raise BankingError(f"Customer {customer_id} not found")

    # Account operations
    def create_account(self, customer_id: str, account_type: str = "checking") -> Account:
        if customer_id not in self.customers:
            raise BankingError(f"Customer {customer_id} not found")
        acct = Account(customer_id=customer_id, account_type=account_type)
        self.accounts[acct.id] = acct
        return acct

    def get_account(self, account_id: str) -> Account:
        try:
            return self.accounts[account_id]
        except KeyError:
            raise AccountNotFoundError(f"Account {account_id} not found")

    def deposit(self, account_id: str, amount: Decimal) -> Transaction:
        acct = self.get_account(account_id)
        tx = acct.deposit(amount)
        self.transactions.append(tx)
        return tx

    def withdraw(self, account_id: str, amount: Decimal) -> Transaction:
        acct = self.get_account(account_id)
        tx = acct.withdraw(amount)
        self.transactions.append(tx)
        return tx

    def transfer(self, from_account_id: str, to_account_id: str, amount: Decimal) -> Transaction:
        if amount <= 0:
            raise ValueError("Transfer amount must be positive")
        from_acct = self.get_account(from_account_id)
        to_acct = self.get_account(to_account_id)

        if from_acct.balance < amount:
            raise InsufficientFundsError(f"Account {from_account_id} has insufficient funds")

        # perform transfer
        from_acct.balance = (from_acct.balance - amount).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        to_acct.balance = (to_acct.balance + amount).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)

        tx = Transaction(from_account=from_account_id, to_account=to_account_id, amount=amount, type="transfer")
        self.transactions.append(tx)
        return tx

    def get_balance(self, account_id: str) -> Decimal:
        acct = self.get_account(account_id)
        return acct.balance

    def list_accounts_for_customer(self, customer_id: str) -> List[Account]:
        return [acct for acct in self.accounts.values() if acct.customer_id == customer_id]

    def get_transactions_for_account(self, account_id: str) -> List[Transaction]:
        return [tx for tx in self.transactions if tx.from_account == account_id or tx.to_account == account_id]

    # Convenience: serialize small snapshots
    def snapshot(self):
        return {
            "customers": [asdict(c) for c in self.customers.values()],
            "accounts": [asdict(a) for a in self.accounts.values()],
            "transactions": [asdict(t) for t in self.transactions],
        }
