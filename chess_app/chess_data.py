from cleaning import to_row, from_chesscom, from_lichess, from_otb, get
import pandas as pd
import streamlit as st

@st.cache_data(show_spinner="Loading games...")
def load_games():
    rows = [to_row(p, t, "chess.com") for p, t in from_chesscom("VinoSpilo")]
    rows += [to_row(p, t, "lichess") for p, t in from_lichess("zaizazai")]
    df = pd.DataFrame(rows)
    df["played_at"] = pd.to_datetime(df["played_at"], format="%Y.%m.%d %H:%M:%S",
                                    errors="coerce", utc=True)
    df["my_elo"] = pd.to_numeric(df["my_elo"], errors="coerce")
    df["opp_elo"] = pd.to_numeric(df["opp_elo"], errors="coerce")

    # same names on both sites
    df["time_class"] = df["time_class"].replace(
        {"correspondence": "daily", "ultraBullet": "bullet"})

    # result from your point of view: 1 win, 0.5 draw, 0 loss
    white_score = df["result"].map({"1-0": 1.0, "0-1": 0.0, "1/2-1/2": 0.5})
    df["my_score"] = white_score.where(df["my_color"] == "white", 1 - white_score)

    # remove or mark problem games
    df = df.drop_duplicates("game_id")
    df = df.dropna(subset=["my_score"])       # unfinished games
    df["too_short"] = df["plies"] < 10        # under 5 moves each
    clean = df[~df["too_short"]]              # implements the definition of too short and remwoves those games
    return clean