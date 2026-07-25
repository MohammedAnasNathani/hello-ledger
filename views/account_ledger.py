"""General Ledger — every account's activity, or one account's full story."""

from datetime import date

import streamlit as st

import ledger
from ui import account_labels, get_conn, md_money, page_header

ALL_ACCOUNTS = "📖 All accounts — the full general ledger"

MONEY_CONFIG = {
    "Debit": st.column_config.NumberColumn("Debit", format="dollar"),
    "Credit": st.column_config.NumberColumn("Credit", format="dollar"),
    "Balance": st.column_config.NumberColumn("Balance", format="dollar"),
}


def activity_table(rows):
    st.dataframe(
        [
            {
                "Date": r["date"],
                "Description": r["description"],
                "Debit": r["debit_cents"] / 100 if r["debit_cents"] else None,
                "Credit": r["credit_cents"] / 100 if r["credit_cents"] else None,
                "Balance": r["balance_cents"] / 100,
            }
            for r in rows
        ],
        hide_index=True,
        width="stretch",
        column_config=MONEY_CONFIG,
    )


def _date_bounds():
    """Optional From/To pickers. Empty means 'no bound on that side'."""
    col_a, col_b = st.columns(2)
    with col_a:
        use_from = st.checkbox("Filter from date", value=False)
        date_from = (
            st.date_input("From", value=date(date.today().year, 1, 1), disabled=not use_from)
            if use_from
            else None
        )
    with col_b:
        use_to = st.checkbox("Filter to date", value=False)
        date_to = (
            st.date_input("To", value=date.today(), disabled=not use_to) if use_to else None
        )
    from_s = date_from.isoformat() if date_from else None
    to_s = date_to.isoformat() if date_to else None
    if from_s and to_s and from_s > to_s:
        st.warning("From is after To — swap the dates or clear one side.")
        st.stop()
    return from_s, to_s


conn = get_conn()
page_header(
    "General Ledger",
    "The books themselves — every entry, account by account, with running balances.",
)

accounts = ledger.list_accounts(conn)
if not accounts:
    st.info("No accounts yet — set up your chart of accounts first.")
    st.page_link("views/accounts.py", label="Go to Chart of Accounts", icon="📒")
    st.stop()

labels = account_labels(accounts)
choice = st.selectbox("View", [ALL_ACCOUNTS] + list(labels))
date_from, date_to = _date_bounds()
filtered = date_from is not None or date_to is not None

if choice == ALL_ACCOUNTS:
    any_activity = False
    for account in accounts:
        rows = ledger.account_ledger(
            conn, account["id"], date_from=date_from, date_to=date_to
        )
        # When filtered, a lone opening row with zero activity still "counts"
        # as something to show if opening != 0; otherwise skip empty accounts.
        real = [r for r in rows if not r.get("is_opening")]
        if not rows or (filtered and not real and rows[0]["balance_cents"] == 0):
            continue
        any_activity = True
        normal = "debit" if account["type"] in ledger.DEBIT_NORMAL else "credit"
        end_bal = rows[-1]["balance_cents"]
        header = (
            f"{account['number']} — {account['name']}  ·  "
            f"ending balance {md_money(end_bal)} {normal}"
        )
        with st.expander(header, expanded=False):
            n_activity = len(real)
            st.caption(
                f"{account['type']} account — {n_activity} "
                f"{'entries in range' if filtered else 'entries'}, "
                f"balance in its normal {normal} direction."
            )
            activity_table(rows)
    if not any_activity:
        if filtered:
            st.info("No activity in this date range — try widening From/To.")
        else:
            st.info("No activity anywhere yet — post a journal entry or run Get Started.")
else:
    account_id = labels[choice]
    rows = ledger.account_ledger(
        conn, account_id, date_from=date_from, date_to=date_to
    )
    real = [r for r in rows if not r.get("is_opening")]
    if not rows or (filtered and not real and (not rows or rows[0]["balance_cents"] == 0)):
        if filtered:
            st.info("No activity in this account for that date range.")
        else:
            st.info("No activity in this account yet — post a journal entry that touches it.")
    else:
        account = next(a for a in accounts if a["id"] == account_id)
        normal = "debit" if account["type"] in ledger.DEBIT_NORMAL else "credit"
        st.caption(
            f"{account['type']} account — balance shown in its normal {normal} direction."
        )
        if filtered and rows and rows[0].get("is_opening"):
            st.markdown(
                f"**Opening balance: {md_money(rows[0]['balance_cents'])}** "
                f"(activity before {date_from or '…'})"
            )
        activity_table(rows)
        st.markdown(f"**Ending balance: {md_money(rows[-1]['balance_cents'])}**")
