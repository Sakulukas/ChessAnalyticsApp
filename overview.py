import streamlit as st
from chess_data import load_games

st.title("Overview")
games = load_games()

choice = st.selectbox("Time class", ["all"] + sorted(games["time_class"].unique()))
if choice != "all":
    games = games[games["time_class"] == choice]

st.metric("Games", len(games))
st.metric("Score", f"{games['my_score'].mean():.0%}")
st.bar_chart(games["time_class"].value_counts())