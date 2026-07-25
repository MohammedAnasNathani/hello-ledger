"""Balance sheet equation holds for a simple set of postings."""

import ledger


def test_balance_sheet_equation():
    conn = ledger.connect(":memory:")
    ledger.add_account(conn, "1000", "Cash", "Asset")
    ledger.add_account(conn, "1100", "Supplies", "Asset")
    ledger.add_account(conn, "2000", "Accounts Payable", "Liability")
    ledger.add_account(conn, "3000", "Owner Capital", "Equity")
    ledger.add_account(conn, "4000", "Sales", "Revenue")
    ledger.add_account(conn, "5000", "Rent", "Expense")
    a = {row["number"]: row["id"] for row in ledger.list_accounts(conn)}

    # Owner invests $1,000 cash
    ledger.post_entry(
        conn,
        "2026-01-01",
        "Owner investment",
        [(a["1000"], 100_000, 0), (a["3000"], 0, 100_000)],
    )
    # Earn $200 cash revenue
    ledger.post_entry(
        conn,
        "2026-01-02",
        "Sale",
        [(a["1000"], 20_000, 0), (a["4000"], 0, 20_000)],
    )
    # Pay $50 rent
    ledger.post_entry(
        conn,
        "2026-01-03",
        "Rent",
        [(a["5000"], 5_000, 0), (a["1000"], 0, 5_000)],
    )
    # Buy $30 supplies on credit
    ledger.post_entry(
        conn,
        "2026-01-04",
        "Supplies on account",
        [(a["1100"], 3_000, 0), (a["2000"], 0, 3_000)],
    )

    sheet = ledger.balance_sheet(conn)
    # Cash 1150 + Supplies 30 = 1180 assets
    assert sheet["total_assets"] == 118_000
    assert sheet["net_income_cents"] == 15_000  # 200 - 50
    assert sheet["total_liabilities"] + sheet["total_equity"] == sheet["total_assets"]
