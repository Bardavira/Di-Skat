import streamlit as st
import pandas as pd

st.set_page_config(page_title="Skat Analytics", layout="wide")

st.title("🃏 Skat Analytics Dashboard")

# Temporary fake data (we'll replace later)
data = {
    "player": ["Alice", "Bob", "Charlie"],
    "winrate": [0.62, 0.48, 0.71],
    "avg_score": [920, 740, 1100],
}

df = pd.DataFrame(data)

col1, col2 = st.columns(2)

with col1:
    st.subheader("Winrate")
    st.bar_chart(df.set_index("player")["winrate"])

with col2:
    st.subheader("Average Score")
    st.bar_chart(df.set_index("player")["avg_score"])

st.subheader("Raw Data")
st.dataframe(df)