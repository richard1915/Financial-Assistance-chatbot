# app.py
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from chatbot import finance_chatbot
from insights import budget_summary, spending_insights

# ------------------ Streamlit Config ------------------
st.set_page_config(page_title="Personal Finance Assistant", page_icon="💰", layout="centered")
st.title("💰 Personal Finance Assistant")
st.caption("Chat (IBM Granite) + Budget Summary, Insights & GST Calculator")

# -------------------- Tabs --------------------
tab_chat, tab_budget, tab_gst = st.tabs(["🗣️ Chat", "📊 Budget Planner", "💵 GST Calculator"])

# -------------------- Sidebar: Chat History --------------------
st.sidebar.header("💬 Chat History")
if "history" not in st.session_state:
    st.session_state.history = []

for who, msg in st.session_state.history:
    st.sidebar.markdown(f"**You:** {msg}")

# -------------------- Chat Tab --------------------
with tab_chat:
    col1, col2 = st.columns([1, 1])
    with col1:
        user_type = st.radio("Profile", ["student", "employee", "business_owner"], horizontal=True)
    with col2:
        st.write("")

    # User input
    user_msg = st.chat_input("Ask about savings, taxes, or investments… (press Enter)")
    if user_msg:
        st.session_state.history.append(("you", user_msg))
        reply = finance_chatbot(user_msg, user_type=user_type)
        if "bot_replies" not in st.session_state:
            st.session_state.bot_replies = []
        st.session_state.bot_replies.append(reply)

    # Render conversation
    for i, (who, msg) in enumerate(st.session_state.history):
        st.markdown(f"**You:** {msg}")
        if hasattr(st.session_state, "bot_replies") and i < len(st.session_state.bot_replies):
            st.markdown(f"**Bot:** {st.session_state.bot_replies[i]}")

# -------------------- Budget Planner Tab --------------------
with tab_budget:
    st.subheader("Enter your monthly income and expenses")
    with st.form("budget_form", clear_on_submit=False):
        income = st.number_input("Monthly Net Income (₹)", min_value=0.0, step=1000.0)

        st.markdown("**Expenses (₹ / month)**")
        c1, c2 = st.columns(2)
        with c1:
            rent = st.number_input("Rent / Housing", min_value=0.0, step=500.0)
            groceries = st.number_input("Groceries / Food", min_value=0.0, step=100.0)
            utilities = st.number_input("Utilities (Electricity/Water)", min_value=0.0, step=100.0)
            transport = st.number_input("Transport / Commute / Fuel", min_value=0.0, step=100.0)
            emi = st.number_input("Loan EMI (if any)", min_value=0.0, step=100.0)
        with c2:
            insurance = st.number_input("Insurance", min_value=0.0, step=100.0)
            dining = st.number_input("Dining / Restaurants", min_value=0.0, step=100.0)
            entertainment = st.number_input("Entertainment / Shopping", min_value=0.0, step=100.0)
            subscriptions = st.number_input("Subscriptions", min_value=0.0, step=50.0)
            other = st.number_input("Other", min_value=0.0, step=100.0)

        submitted = st.form_submit_button("Generate Summary & Insights")

    if submitted:
        expenses = {
            "rent": rent, "groceries": groceries, "utilities": utilities, "transport": transport,
            "emi": emi, "insurance": insurance, "dining": dining, "entertainment": entertainment,
            "subscriptions": subscriptions, "other": other
        }

        summary = budget_summary(income, expenses)

        rows = []
        for k, v in expenses.items():
            pct = summary.get(f"{k}_pct", 0.0)
            rows.append({"Category": k.capitalize(), "Amount (₹)": round(v, 2), "% of Income": pct})
        rows.append({"Category": "Savings", "Amount (₹)": summary["savings"], "% of Income": summary["Savings_pct"]})
        df = pd.DataFrame(rows).sort_values("Amount (₹)", ascending=False)

        st.markdown("### Summary Table")
        st.dataframe(df, use_container_width=True)

        k1, k2, k3 = st.columns(3)
        k1.metric("Income (₹)", f"{summary['income']:.0f}")
        k2.metric("Total Expenses (₹)", f"{summary['total_expenses']:.0f}")
        k3.metric("Savings (₹)", f"{summary['savings']:.0f}")

        st.markdown("### Spending Breakdown")
        labels = [r["Category"] for r in rows if r["Category"] != "Savings"] + ["Savings"]
        values = [r["Amount (₹)"] for r in rows if r["Category"] != "Savings"] + [summary["savings"]]
        fig = plt.figure()
        plt.pie(values, labels=labels, autopct="%1.1f%%", startangle=90)
        plt.axis("equal")
        st.pyplot(fig)

        st.markdown("### Insights & Suggestions")
        tips = spending_insights(income, expenses)
        for t in tips:
            st.write(f"- {t}")

        savings_rate = (summary["savings"] / summary["income"] * 100.0) if summary["income"] > 0 else 0.0
        st.markdown("### Auto-Generated Budget Summary")
        st.write(
            f"You're saving **₹{summary['savings']:.0f}** (~{savings_rate:.1f}% of income). "
            f"Total monthly expenses are ₹{summary['total_expenses']:.0f}."
        )

# -------------------- GST Calculator Tab --------------------
with tab_gst:
    st.subheader("GST Calculator for Products in India")
    with st.form("gst_form", clear_on_submit=False):
        product = st.text_input("Product Name / Category (e.g., Food, Vehicle, Electronics)")
        price = st.number_input("Product Price (₹)", min_value=0.0, step=10.0)
        gst_rate = st.selectbox("GST Rate (%)", [0, 5, 12, 18, 28])
        calc_submit = st.form_submit_button("Calculate GST & Total Price")

    if calc_submit:
        gst_amount = price * gst_rate / 100
        total_price = price + gst_amount
        st.write(f"**Product:** {product}")
        st.write(f"**Price before GST:** ₹{price:.2f}")
        st.write(f"**GST @ {gst_rate}%:** ₹{gst_amount:.2f}")
        st.write(f"**Total Price:** ₹{total_price:.2f}")
