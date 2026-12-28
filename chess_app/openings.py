import streamlit as st
from chess_data import load_games

st.title("Openings")
games = load_games()

detailed = st.checkbox("Show variations")
column = "variation" if detailed else "opening"

table = games.groupby([column, "my_color"])["my_score"].agg(["count", "mean"])
st.dataframe(table.sort_values("count", ascending=False))