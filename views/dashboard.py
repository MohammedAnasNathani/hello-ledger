"""Dashboard — cash, period revenue, and the latest journal activity."""

from datetime import date

import streamlit as st

import ledger
from ui import get_conn, page_header

conn = get_conn()
page_header(
    "Dashboard",
    "A one-screen pulse check: cash on hand, revenue for the period, recent entries.",
)

accounts = ledger.list_accounts(conn)
if not accounts:
    st.info("Nothing to show yet — run Get Started or add accounts first.")
    st.page_link("views/get_started.py", label="Go to Get Started", icon="🚀")
    st.stop()

year = date.today().year
col_a, col_b = st.columns(2)
with col_a:
    rev_from = st.date_input("Revenue from", value=date(year, 1, 1))
with col_b:
    rev_to = st.date_input("Revenue to", value=date(year, 3, 31))

if rev_from > rev_to:
    st.warning("Revenue From is after To.")
    st.stop()

snap = ledger.dashboard_snapshot(
    conn,
    revenue_from=rev_from.isoformat(),
    revenue_to=rev_to.isoformat(),
    recent_limit=5,
)

m1, m2 = st.columns(2)
m1.metric("Cash on hand", f"${ledger.format_money(snap['cash_cents'])}")
m2.metric(
    f"Revenue ({rev_from.isoformat()} → {rev_to.isoformat()})",
    f"${ledger.format_money(snap['revenue_cents'])}",
)

st.divider()
st.subheader("Five most recent journal entries")
recent = snap["recent_entries"]
if not recent:
    st.info("No journal entries yet — post one from Journal Entries.")
    st.page_link("views/journal.py", label="Go to Journal Entries", icon="✏️")
else:
    st.dataframe(
        [
            {
                "Date": r["entry_date"],
                "Description": r["description"],
                "Lines": r["line_count"],
                "Amount": (r["total_cents"] or 0) / 100,
            }
            for r in recent
        ],
        hide_index=True,
        width="stretch",
        column_config={
            "Amount": st.column_config.NumberColumn("Amount", format="dollar"),
        },
    )
