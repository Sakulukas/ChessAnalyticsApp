import io

import chess.pgn
import pandas as pd
import streamlit as st
from chess_data import load_games

st.title("Openings")
games = load_games()

detailed = st.checkbox("Show variations")
column = "variation" if detailed else "opening"

table = games.groupby([column, "my_color"])["my_score"].agg(["count", "mean"])
st.dataframe(table.sort_values("count", ascending=False))

st.divider()
st.header("Against a specific opening")

text = st.text_input("Moves, ending with your opponent's move", "1. e4")
entered = chess.pgn.read_game(io.StringIO(text))

if entered is None or entered.errors or not entered.next():
    st.warning("I can't read that. Try something like 1. e4 or 1. e4 c5")
    st.stop()

moves = [m.uci() for m in entered.mainline_moves()]
start = " ".join(moves) + " "

# an odd number of moves means White moved last, so the opponent is White
if len(moves) % 2 == 1:
    my_color, opponent = "black", "White"
else:
    my_color, opponent = "white", "Black"

general = games[games["my_color"] == my_color]
against = general[general["moves"].str.startswith(start)]

if against.empty:
    st.info(f"You have no games against {text} with the {my_color} pieces.")
    st.stop()

def win_rate(table):
    return (table["my_score"] == 1).mean() * 100

here = win_rate(against)
usual = win_rate(general)

col1, col2, col3 = st.columns(3)
col1.metric(f"Win rate against {text}", f"{here:.0f}%", f"{here - usual:+.0f} points")
col2.metric(f"Win rate against {opponent} overall", f"{usual:.0f}%")
col3.metric("Games", f"{len(against)} of {len(general)}")

def shares(table):
    return table["my_score"].map({1: "win", 0.5: "draw", 0: "loss"}).value_counts(normalize=True) * 100

comparison = pd.DataFrame({text: shares(against), f"all games against {opponent}": shares(general)})
st.dataframe(comparison.reindex(["win", "draw", "loss"]).fillna(0).round(1))