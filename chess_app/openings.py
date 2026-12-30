import io

import chess.pgn
import pandas as pd
import streamlit as st
from chess_data import load_games
from scipy.stats import binomtest, fisher_exact

st.title("Openings")
games = load_games()

detailed = st.checkbox("Show variations")
column = "variation" if detailed else "opening"

amount = st.number_input("Number of openings", min_value=1, value=10)

color = st.radio("My color", ["both", "white", "black"], horizontal=True)
mine = games if color == "both" else games[games["my_color"] == color]

top = mine[column].value_counts().head(amount).index
shown = mine[mine[column].isin(top)]

table = shown.groupby([column, "my_color"])["my_score"].agg(["count", "mean"])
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

others = general.drop(against.index)

if others.empty:
    st.info("You have no other games to compare with.")
    st.stop()

wins_here = int((against["my_score"] == 1).sum())
wins_others = int((others["my_score"] == 1).sum())

p = fisher_exact([
    [wins_here, len(against) - wins_here],
    [wins_others, len(others) - wins_others],
]).pvalue
margin = binomtest(wins_here, len(against)).proportion_ci(method="wilson")

st.subheader("Is the difference more than chance?")
st.write(f"Win rate in all your other games against {opponent}: {win_rate(others):.0f}%")
st.write(f"Plausible range for your true win rate against {text}: "
         f"{margin.low:.0%} to {margin.high:.0%}")
st.write(f"p-value: {p:.2f}")

if p < 0.05:
    st.success("This difference would be unusual if it were only chance.")
else:
    st.info("There isn't enough evidence that this is more than chance.")