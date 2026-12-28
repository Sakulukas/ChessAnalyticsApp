import streamlit as st
from chess_data import load_games

st.title("Openings")
games = load_games()

table = games.groupby(["eco", "my_color"])["my_score"].agg(["count", "mean"])
st.dataframe(table.sort_values("count", ascending=False))