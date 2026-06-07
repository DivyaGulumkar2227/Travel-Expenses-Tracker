
import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime
from sklearn.linear_model import LinearRegression
import numpy as np

conn = sqlite3.connect("expenses.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute('''
CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT,
    category TEXT,
    amount REAL,
    description TEXT
)
''')
conn.commit()

st.set_page_config(page_title="Travel Expense Tracker", layout="wide")

st.title("✈️ Travel Expense Tracker")

menu = ["Add Expense", "View Expenses", "Reports", "Budget Prediction"]
choice = st.sidebar.selectbox("Menu", menu)

if choice == "Add Expense":
    st.subheader("Add New Expense")

    date = st.date_input("Date", datetime.today())
    category = st.selectbox("Category", ["Food", "Transport", "Hotel", "Shopping", "Other"])
    amount = st.number_input("Amount", min_value=0.0, format="%.2f")
    description = st.text_area("Description")

    if st.button("Save Expense"):
        cursor.execute(
            "INSERT INTO expenses (date, category, amount, description) VALUES (?, ?, ?, ?)",
            (str(date), category, amount, description)
        )
        conn.commit()
        st.success("Expense Added Successfully!")

elif choice == "View Expenses":
    st.subheader("All Expenses")

    df = pd.read_sql_query("SELECT * FROM expenses", conn)

    if not df.empty:
        st.dataframe(df, use_container_width=True)
    else:
        st.info("No expenses found.")

elif choice == "Reports":
    st.subheader("Expense Reports")

    df = pd.read_sql_query("SELECT * FROM expenses", conn)

    if not df.empty:
        category_report = df.groupby("category")["amount"].sum()

        st.write("### Category-wise Spending")
        st.bar_chart(category_report)

        total = df["amount"].sum()
        st.metric("Total Spending", f"₹{total:.2f}")
    else:
        st.info("No data available for reports.")

elif choice == "Budget Prediction":
    st.subheader("Budget Prediction")

    df = pd.read_sql_query("SELECT * FROM expenses", conn)

    if len(df) > 1:
        df["id"] = range(1, len(df) + 1)

        X = np.array(df["id"]).reshape(-1, 1)
        y = df["amount"]

        model = LinearRegression()
        model.fit(X, y)

        next_id = np.array([[len(df) + 1]])
        prediction = model.predict(next_id)[0]

        st.success(f"Predicted Next Expense Budget: ₹{prediction:.2f}")
    else:
        st.warning("Add more expenses for prediction.")
