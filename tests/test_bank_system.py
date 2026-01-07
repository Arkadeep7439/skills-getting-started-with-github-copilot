from decimal import Decimal
import pytest

from src.bank_system import Bank, InsufficientFundsError


def test_create_customer_and_account():
    b = Bank()
    c = b.create_customer("Alice", "alice@example.com")
    acct = b.create_account(c.id)
    assert acct.customer_id == c.id
    assert acct.balance == Decimal('0.00')


def test_deposit_and_withdraw():
    b = Bank()
    c = b.create_customer("Bob", "bob@example.com")
    acct = b.create_account(c.id)
    b.deposit(acct.id, Decimal('100.00'))
    assert b.get_balance(acct.id) == Decimal('100.00')
    b.withdraw(acct.id, Decimal('25.50'))
    assert b.get_balance(acct.id) == Decimal('74.50')


def test_transfer():
    b = Bank()
    c1 = b.create_customer("Carl", "carl@example.com")
    c2 = b.create_customer("Dana", "dana@example.com")
    a1 = b.create_account(c1.id)
    a2 = b.create_account(c2.id)
    b.deposit(a1.id, Decimal('200.00'))
    b.transfer(a1.id, a2.id, Decimal('75.25'))
    assert b.get_balance(a1.id) == Decimal('124.75')
    assert b.get_balance(a2.id) == Decimal('75.25')


def test_insufficient_funds():
    b = Bank()
    c = b.create_customer("Eve", "eve@example.com")
    a = b.create_account(c.id)
    b.deposit(a.id, Decimal('10.00'))
    with pytest.raises(InsufficientFundsError):
        b.withdraw(a.id, Decimal('20.00'))
