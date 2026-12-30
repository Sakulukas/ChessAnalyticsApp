import streamlit as st
from board import show_board
from chess_data import load_games
from saved import load_saved, set_saved
import pandas as pd
from engine import analyse

game_id = st.session_state.get("game_id")
if game_id is None:
    st.info("Click a game on the Openings page first.")
    st.stop()

games = load_games()
game = games[games["game_id"] == game_id].iloc[0]

st.title(f"Game against {game['opponent']}")
st.caption(f"{game['variation']} | {game['time_class']} | {game['result']} | you were {game['my_color']}")

save = st.toggle("Save this game", value=game_id in load_saved(), key=f"save {game_id}")
set_saved(game_id, save)

if not st.toggle("Analyse with Stockfish", key=f"analyse {game_id}"):
    show_board(game["pgn"], game["my_color"])
    st.stop()

pgn, mistakes, white_chances = analyse(game["pgn"])
show_board(pgn, game["my_color"])

st.subheader("White's chances after each half-move, in %")
st.line_chart(white_chances)

mine = [m for m in mistakes if m["player"] == game["my_color"]]
if mine:
    st.subheader("Your mistakes")
    st.dataframe(pd.DataFrame(mine).drop(columns="player"), hide_index=True)