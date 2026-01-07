from decimal import Decimal
import tempfile

from src.sqlite_store import PersistentBank


def test_persistent_bank_roundtrip(tmp_path):
    db = tmp_path / "test.db"
    b = PersistentBank(str(db))
    c = b.create_customer("Fred", "fred@example.com")
    a = b.create_account(c.id)
    b.deposit(a.id, Decimal('50.00'))

    # create a new PersistentBank pointing to same DB
    b2 = PersistentBank(str(db))
    assert c.id in b2.customers
    assert a.id in b2.accounts
    assert b2.get_balance(a.id) == Decimal('50.00')
