import streamlit as st

st.set_page_config(page_title="Chess Analysis", layout="wide")

page = st.navigation([
    st.Page("overview.py", title="Overview"),
    st.Page("openings.py", title="Openings"),
        st.Page("game.py", title="Game"),
])
page.run()