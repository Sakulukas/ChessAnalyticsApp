import json

import streamlit as st

VIEWER = "https://cdn.jsdelivr.net/npm/@lichess-org/pgn-viewer@2.7.3/dist/lichess-pgn-viewer"

PAGE = """
<link rel="stylesheet" href="VIEWER.css">
<style>
  body { margin: 0; font-family: sans-serif; }
  cg-board { background: repeating-conic-gradient(#b58863 0 25%, #f0d9b5 0 50%) 0 0 / 25% 25% !important; }
</style>
<div id="board"></div>
<script type="module">
  import LichessPgnViewer from "VIEWER.min.js";
  LichessPgnViewer(document.getElementById("board"), { pgn: PGN, orientation: COLOR });
</script>
"""


def show_board(pgn, my_color):
    # json.dumps turns Python text into text that JavaScript can read
    pgn_js = json.dumps(pgn).replace("<", "\\u003c")
    page = PAGE.replace("VIEWER", VIEWER).replace("COLOR", json.dumps(my_color))
    st.iframe(page.replace("PGN", pgn_js), height=650)