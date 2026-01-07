from decimal import Decimal
import tempfile
from src import cli
from src.sqlite_store import PersistentBank


def run_cli(argv):
    # run the CLI main with argv list
    return cli.main(argv)


def test_cli_create_and_persist(tmp_path):
    db = tmp_path / "cli.db"
    # create customer
    rc = run_cli(["--db", str(db), "create-customer", "Gina", "gina@example.com"])
    assert rc == 0
    # list customers is not a command; create account needs customer_id so fetch from DB
    b = PersistentBank(str(db))
    customer_ids = list(b.customers.keys())
    assert customer_ids
    cid = customer_ids[0]
    rc = run_cli(["--db", str(db), "create-account", cid])
    assert rc == 0
    b2 = PersistentBank(str(db))
    acct_ids = list(b2.accounts.keys())
    assert acct_ids
    aid = acct_ids[0]
    rc = run_cli(["--db", str(db), "deposit", aid, "123.45"])
    assert rc == 0
    b3 = PersistentBank(str(db))
    assert b3.get_balance(aid) == Decimal('123.45')
