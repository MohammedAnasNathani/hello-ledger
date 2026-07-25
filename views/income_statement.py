"""Income Statement — Revenue − Expenses = Net income."""

import streamlit as st

import ledger
from ui import get_conn, md_money, page_header

conn = get_conn()
page_header(
    "Income Statement",
    "Did we make a profit? Revenue minus expenses for the period on the books.",
)

stmt = ledger.income_statement(conn)
if not stmt["revenues"] and not stmt["expenses"]:
    st.info("Nothing to show yet — post revenue or expense entries first.")
    st.page_link("views/journal.py", label="Go to Journal Entries", icon="✏️")
    st.stop()


def _section(title, rows, total):
    st.subheader(title)
    if not rows:
        st.caption(f"No {title.lower()} yet.")
        return
    st.dataframe(
        [
            {
                "Number": r["number"],
                "Account": r["name"],
                "Amount": r["amount_cents"] / 100,
            }
            for r in rows
        ],
        hide_index=True,
        width="stretch",
        column_config={
            "Amount": st.column_config.NumberColumn("Amount", format="dollar"),
        },
    )
    st.markdown(f"**Total {title}: {md_money(total)}**")


_section("Revenue", stmt["revenues"], stmt["total_revenue"])
st.divider()
_section("Expenses", stmt["expenses"], stmt["total_expenses"])
st.divider()

net = stmt["net_income_cents"]
st.markdown(f"### Net income: {md_money(net)}")
if net > 0:
    st.success("Profit — revenue exceeds expenses.")
elif net < 0:
    st.warning("Loss — expenses exceed revenue.")
else:
    st.info("Break-even — revenue equals expenses.")
