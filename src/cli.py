"""Command-line interface for the banking system."""

from decimal import Decimal
import argparse
import sys

from .sqlite_store import PersistentBank

# Bank instance will be created per invocation so we can pass a DB path via --db
bank: PersistentBank | None = None


def parse_args(argv):
    p = argparse.ArgumentParser(prog="bank")
    p.add_argument("--db", default=":memory:", help="SQLite DB path (default in-memory)")
    sub = p.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("create-customer")
    c.add_argument("name")
    c.add_argument("email")

    a = sub.add_parser("create-account")
    a.add_argument("customer_id")
    a.add_argument("--type", default="checking", dest="account_type")

    d = sub.add_parser("deposit")
    d.add_argument("account_id")
    d.add_argument("amount")

    w = sub.add_parser("withdraw")
    w.add_argument("account_id")
    w.add_argument("amount")

    t = sub.add_parser("transfer")
    t.add_argument("from_account")
    t.add_argument("to_account")
    t.add_argument("amount")

    b = sub.add_parser("balance")
    b.add_argument("account_id")

    la = sub.add_parser("list-accounts")
    la.add_argument("customer_id")

    lt = sub.add_parser("list-transactions")
    lt.add_argument("account_id")

    return p.parse_args(argv)


def main(argv=None):
    args = parse_args(sys.argv[1:] if argv is None else argv)
    # instantiate a PersistentBank using the --db option so CLI calls are durable
    global bank
    bank = PersistentBank(args.db)

    try:
        if args.cmd == "create-customer":
            cust = bank.create_customer(args.name, args.email)
            print(f"Customer created: {cust.id}")

        elif args.cmd == "create-account":
            acct = bank.create_account(args.customer_id, account_type=args.account_type)
            print(f"Account created: {acct.id}")

        elif args.cmd == "deposit":
            amt = Decimal(args.amount)
            tx = bank.deposit(args.account_id, amt)
            print(f"Deposit OK: {tx.amount}")

        elif args.cmd == "withdraw":
            amt = Decimal(args.amount)
            tx = bank.withdraw(args.account_id, amt)
            print(f"Withdraw OK: {tx.amount}")

        elif args.cmd == "transfer":
            amt = Decimal(args.amount)
            tx = bank.transfer(args.from_account, args.to_account, amt)
            print(f"Transfer OK: {tx.amount}")

        elif args.cmd == "balance":
            bal = bank.get_balance(args.account_id)
            print(f"Balance: {bal}")

        elif args.cmd == "list-accounts":
            accts = bank.list_accounts_for_customer(args.customer_id)
            for a in accts:
                print(f"{a.id} - {a.account_type} - {a.balance}")

        elif args.cmd == "list-transactions":
            txs = bank.get_transactions_for_account(args.account_id)
            for t in txs:
                print(f"{t.id} {t.type} {t.amount} {t.timestamp}")

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
