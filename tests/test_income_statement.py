"""Income statement nets revenue and expenses correctly."""

import ledger


def test_income_statement_net_income():
    conn = ledger.connect(":memory:")
    ledger.add_account(conn, "1000", "Cash", "Asset")
    ledger.add_account(conn, "4000", "Sales", "Revenue")
    ledger.add_account(conn, "5000", "Rent", "Expense")
    a = {row["number"]: row["id"] for row in ledger.list_accounts(conn)}

    ledger.post_entry(
        conn, "2026-01-02", "Sale",
        [(a["1000"], 20_000, 0), (a["4000"], 0, 20_000)],
    )
    ledger.post_entry(
        conn, "2026-01-03", "Rent",
        [(a["5000"], 5_000, 0), (a["1000"], 0, 5_000)],
    )

    stmt = ledger.income_statement(conn)
    assert stmt["total_revenue"] == 20_000
    assert stmt["total_expenses"] == 5_000
    assert stmt["net_income_cents"] == 15_000
    assert len(stmt["revenues"]) == 1
    assert len(stmt["expenses"]) == 1
