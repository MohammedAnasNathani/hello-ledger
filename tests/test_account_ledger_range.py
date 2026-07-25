"""Date-range filter keeps opening balance and window activity correct."""

import ledger


def _seed(conn):
    ledger.add_account(conn, "1000", "Cash", "Asset")
    a = {row["number"]: row["id"] for row in ledger.list_accounts(conn)}
    # Dec: +$100 cash
    ledger.post_entry(
        conn,
        "2025-12-15",
        "Opening capital",
        [(a["1000"], 10_000, 0), (a["1000"], 0, 0)],  # will fail - need two accounts
    )


def test_date_range_includes_opening_balance():
    conn = ledger.connect(":memory:")
    ledger.add_account(conn, "1000", "Cash", "Asset")
    ledger.add_account(conn, "3000", "Capital", "Equity")
    a = {row["number"]: row["id"] for row in ledger.list_accounts(conn)}

    # Before window: invest $1,000
    ledger.post_entry(
        conn,
        "2025-12-15",
        "Owner investment",
        [(a["1000"], 100_000, 0), (a["3000"], 0, 100_000)],
    )
    # Inside January: spend $50
    ledger.post_entry(
        conn,
        "2026-01-10",
        "Supplies",
        [(a["3000"], 5_000, 0), (a["1000"], 0, 5_000)],
    )
    # After window
    ledger.post_entry(
        conn,
        "2026-02-01",
        "More spend",
        [(a["3000"], 1_000, 0), (a["1000"], 0, 1_000)],
    )

    rows = ledger.account_ledger(
        conn, a["1000"], date_from="2026-01-01", date_to="2026-01-31"
    )
    assert rows[0]["is_opening"] is True
    assert rows[0]["description"] == "Opening balance"
    assert rows[0]["balance_cents"] == 100_000  # Dec investment

    activity = [r for r in rows if not r["is_opening"]]
    assert len(activity) == 1
    assert activity[0]["description"] == "Supplies"
    assert activity[0]["balance_cents"] == 95_000  # 1000 - 50

    # February row excluded
    assert all(r["date"] <= "2026-01-31" or r["is_opening"] for r in rows)


def test_unfiltered_ledger_unchanged_shape():
    conn = ledger.connect(":memory:")
    ledger.add_account(conn, "1000", "Cash", "Asset")
    ledger.add_account(conn, "4000", "Sales", "Revenue")
    a = {row["number"]: row["id"] for row in ledger.list_accounts(conn)}
    ledger.post_entry(
        conn,
        "2026-01-02",
        "Sale",
        [(a["1000"], 20_000, 0), (a["4000"], 0, 20_000)],
    )
    rows = ledger.account_ledger(conn, a["1000"])
    assert len(rows) == 1
    assert "is_opening" not in rows[0]
    assert rows[0]["balance_cents"] == 20_000


def test_empty_range_still_shows_opening():
    conn = ledger.connect(":memory:")
    ledger.add_account(conn, "1000", "Cash", "Asset")
    ledger.add_account(conn, "3000", "Capital", "Equity")
    a = {row["number"]: row["id"] for row in ledger.list_accounts(conn)}
    ledger.post_entry(
        conn,
        "2025-06-01",
        "Seed",
        [(a["1000"], 50_000, 0), (a["3000"], 0, 50_000)],
    )
    rows = ledger.account_ledger(
        conn, a["1000"], date_from="2026-01-01", date_to="2026-01-31"
    )
    assert len(rows) == 1
    assert rows[0]["is_opening"] is True
    assert rows[0]["balance_cents"] == 50_000
