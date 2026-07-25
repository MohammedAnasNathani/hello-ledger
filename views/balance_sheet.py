"""Balance Sheet — Assets = Liabilities + Equity."""

import streamlit as st

import ledger
from ui import get_conn, md_money, page_header

conn = get_conn()
page_header(
    "Balance Sheet",
    "What the business owns and owes. Assets must equal Liabilities + Equity.",
)

sheet = ledger.balance_sheet(conn)
has_rows = sheet["assets"] or sheet["liabilities"] or sheet["equity"]

if not has_rows:
    st.info("Nothing to show yet — set up accounts and post an entry first.")
    st.page_link("views/accounts.py", label="Go to Chart of Accounts", icon="📒")
    st.stop()


def _section(title, rows, total):
    st.subheader(title)
    if not rows:
        st.caption("No balances in this section.")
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


_section("Assets", sheet["assets"], sheet["total_assets"])
st.divider()
_section("Liabilities", sheet["liabilities"], sheet["total_liabilities"])
st.divider()
_section("Equity", sheet["equity"], sheet["total_equity"])

st.divider()
left = sheet["total_assets"]
right = sheet["total_liabilities"] + sheet["total_equity"]
st.markdown(
    f"**Assets {md_money(left)} · Liabilities + Equity {md_money(right)}**"
)

if left == right:
    st.success("✓ The accounting equation holds — Assets = Liabilities + Equity.")
else:
    st.error(
        f"Out of balance by {md_money(abs(left - right))}. "
        "Check journal entries for an unbalanced post."
    )
