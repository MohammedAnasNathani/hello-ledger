"""Dashboard snapshot: cash, period revenue, recent entries."""

import ledger


def test_dashboard_cash_and_q1_revenue():
    conn = ledger.connect(":memory:")
    ledger.add_account(conn, "1000", "Cash", "Asset")
    ledger.add_account(conn, "3000", "Capital", "Equity")
    ledger.add_account(conn, "4000", "Sales", "Revenue")
    a = {row["number"]: row["id"] for row in ledger.list_accounts(conn)}

    ledger.post_entry(
        conn,
        "2026-01-05",
        "Investment",
        [(a["1000"], 100_000, 0), (a["3000"], 0, 100_000)],
    )
    ledger.post_entry(
        conn,
        "2026-02-10",
        "Q1 sale",
        [(a["1000"], 25_000, 0), (a["4000"], 0, 25_000)],
    )
    ledger.post_entry(
        conn,
        "2026-04-01",
        "Q2 sale",
        [(a["1000"], 10_000, 0), (a["4000"], 0, 10_000)],
    )

    snap = ledger.dashboard_snapshot(
        conn, revenue_from="2026-01-01", revenue_to="2026-03-31", recent_limit=5
    )
    assert snap["cash_cents"] == 135_000
    assert snap["revenue_cents"] == 25_000
    assert len(snap["recent_entries"]) == 3
    assert snap["recent_entries"][0]["description"] == "Q2 sale"
