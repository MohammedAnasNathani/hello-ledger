"""Chart of Accounts search filter (issue #7)."""

import ledger


def test_empty_query_returns_all():
    conn = ledger.connect(":memory:")
    ledger.add_account(conn, "1000", "Cash", "Asset")
    ledger.add_account(conn, "4000", "Sales", "Revenue")
    accounts = ledger.list_accounts(conn)
    assert len(ledger.filter_accounts(accounts, "")) == 2
    assert len(ledger.filter_accounts(accounts, "   ")) == 2


def test_filter_by_name_fragment():
    conn = ledger.connect(":memory:")
    ledger.add_account(conn, "1000", "Cash", "Asset")
    ledger.add_account(conn, "4000", "Service Revenue", "Revenue")
    ledger.add_account(conn, "4100", "Product Revenue", "Revenue")
    accounts = ledger.list_accounts(conn)
    out = ledger.filter_accounts(accounts, "rev")
    assert [a["number"] for a in out] == ["4000", "4100"]


def test_filter_by_number_prefix():
    conn = ledger.connect(":memory:")
    ledger.add_account(conn, "1000", "Cash", "Asset")
    ledger.add_account(conn, "1100", "AR", "Asset")
    ledger.add_account(conn, "2000", "AP", "Liability")
    accounts = ledger.list_accounts(conn)
    out = ledger.filter_accounts(accounts, "10")
    assert [a["number"] for a in out] == ["1000", "1100"]


def test_no_matches():
    conn = ledger.connect(":memory:")
    ledger.add_account(conn, "1000", "Cash", "Asset")
    accounts = ledger.list_accounts(conn)
    assert ledger.filter_accounts(accounts, "zzz") == []
