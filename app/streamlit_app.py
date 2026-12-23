"""Dashboard of the ETF premium system for Mirae Asset: `streamlit run app/streamlit_app.py`.

Reads only the desk tables (`esw desk`, `data/desk/`) and the forward log; it computes no signal and downloads nothing."""

import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).parent))

import ui  # noqa: E402
from views import about, alarm, chain, funds, future, mirae, money, record, risk, us  # noqa: E402

st.set_page_config(page_title="Gold and silver ETFs", page_icon=":material/monitoring:", layout="wide")
ui.write(ui.CSS)
PAGES = {
    "This evening": [
        st.Page(mirae.page, title="Mirae's funds", default=True),
        st.Page(funds.page, title="All funds", url_path="funds"),
        st.Page(risk.page, title="Risk screen", url_path="risk"),
        st.Page(future.page, title="Metal or future", url_path="future"),
    ],
    "Explain": [st.Page(chain.page, title="Why did the price move?", url_path="chain")],
    "Proof": [
        st.Page(alarm.page, title="Market alarm", url_path="alarm"),
        st.Page(money.page, title="Money", url_path="money"),
        st.Page(record.page, title="Track record", url_path="record"),
    ],
    "Background": [
        st.Page(us.page, title="US commodity ETFs", url_path="us"),
        st.Page(about.page, title="How it works, limits", url_path="about"),
    ],
}
nav = st.navigation(PAGES)
try:
    ui.stamp()
except FileNotFoundError:
    st.error("The tables are missing. Run `python -m esw desk` first.")
    st.stop()
ui.side_bar()
nav.run()
