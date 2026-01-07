"""Simple SQLite persistence for the banking system."""
import sqlite3
from decimal import Decimal
from typing import Optional

from .bank_system import Bank, Customer, Account, Transaction, _now


class SQLiteStore:
    def __init__(self, path: str = ":memory:"):
        self.conn = sqlite3.connect(path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self._ensure_tables()

    def _ensure_tables(self):
        c = self.conn.cursor()
        c.execute(
            """
            CREATE TABLE IF NOT EXISTS customers (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        c.execute(
            """
            CREATE TABLE IF NOT EXISTS accounts (
                id TEXT PRIMARY KEY,
                customer_id TEXT NOT NULL,
                account_type TEXT NOT NULL,
                balance TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY(customer_id) REFERENCES customers(id)
            )
            """
        )
        c.execute(
            """
            CREATE TABLE IF NOT EXISTS transactions (
                id TEXT PRIMARY KEY,
                from_account TEXT,
                to_account TEXT,
                amount TEXT NOT NULL,
                type TEXT NOT NULL,
                timestamp TEXT NOT NULL
            )
            """
        )
        self.conn.commit()

    def save_customer(self, c: Customer):
        self.conn.execute(
            "INSERT OR REPLACE INTO customers (id, name, email, created_at) VALUES (?, ?, ?, ?)",
            (c.id, c.name, c.email, str(c.created_at)),
        )
        self.conn.commit()

    def save_account(self, a: Account):
        self.conn.execute(
            "INSERT OR REPLACE INTO accounts (id, customer_id, account_type, balance, created_at) VALUES (?, ?, ?, ?, ?)",
            (a.id, a.customer_id, a.account_type, str(a.balance), str(a.created_at)),
        )
        self.conn.commit()

    def save_transaction(self, t: Transaction):
        self.conn.execute(
            "INSERT OR REPLACE INTO transactions (id, from_account, to_account, amount, type, timestamp) VALUES (?, ?, ?, ?, ?, ?)",
            (t.id, t.from_account, t.to_account, str(t.amount), t.type, str(t.timestamp)),
        )
        self.conn.commit()

    def load_all(self):
        cur = self.conn.cursor()
        customers = []
        accounts = []
        transactions = []

        for r in cur.execute("SELECT * FROM customers"):
            customers.append(Customer(id=r["id"], name=r["name"], email=r["email"]))

        for r in cur.execute("SELECT * FROM accounts"):
            accounts.append(Account(id=r["id"], customer_id=r["customer_id"], account_type=r["account_type"], balance=Decimal(r["balance"])))

        for r in cur.execute("SELECT * FROM transactions"):
            transactions.append(Transaction(id=r["id"], from_account=r["from_account"], to_account=r["to_account"], amount=Decimal(r["amount"]), type=r["type"]))

        return customers, accounts, transactions


class PersistentBank(Bank):
    def __init__(self, db_path: Optional[str] = None):
        super().__init__()
        self.store = SQLiteStore(db_path or ":memory:")
        # load existing
        customers, accounts, transactions = self.store.load_all()
        for c in customers:
            self.customers[c.id] = c
        for a in accounts:
            self.accounts[a.id] = a
        for t in transactions:
            self.transactions.append(t)

    def create_customer(self, name: str, email: str):
        c = super().create_customer(name, email)
        self.store.save_customer(c)
        return c

    def create_account(self, customer_id: str, account_type: str = "checking"):
        a = super().create_account(customer_id, account_type=account_type)
        self.store.save_account(a)
        return a

    def deposit(self, account_id: str, amount: Decimal):
        tx = super().deposit(account_id, amount)
        self.store.save_account(self.accounts[account_id])
        self.store.save_transaction(tx)
        return tx

    def withdraw(self, account_id: str, amount: Decimal):
        tx = super().withdraw(account_id, amount)
        self.store.save_account(self.accounts[account_id])
        self.store.save_transaction(tx)
        return tx

    def transfer(self, from_account_id: str, to_account_id: str, amount: Decimal):
        tx = super().transfer(from_account_id, to_account_id, amount)
        self.store.save_account(self.accounts[from_account_id])
        self.store.save_account(self.accounts[to_account_id])
        self.store.save_transaction(tx)
        return tx
