"""Dashboard of the ETF premium system for Mirae Asset: `streamlit run app/streamlit_app.py`.

Reads only the desk tables (`esw desk`, `data/desk/`) and the forward log; it computes no signal and downloads nothing."""

import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).parent))

import ui  # noqa: E402
from views import (  # noqa: E402  # fmt: skip
    about,
    alarm,
    chain,
    contra,
    funds,
    future,
    mirae,
    money,
    now,
    oilgas,
    record,
    risk,
    units,
    us,
)

st.set_page_config(page_title="Gold and silver ETFs", page_icon=":material/monitoring:", layout="wide")
ui.write(ui.CSS)
st.session_state["pages"] = {
    "mirae": st.Page(mirae.page, title="Mirae's funds", url_path="mirae"),
    "funds": st.Page(funds.page, title="All funds", url_path="funds"),
    "risk": st.Page(risk.page, title="Risk screen", url_path="risk"),
}
PAGES = {
    "This minute": [st.Page(now.page, title="Now", default=True)],
    "This evening": [
        *st.session_state["pages"].values(),
        st.Page(future.page, title="Metal or future", url_path="future"),
    ],
    "Explain": [
        st.Page(chain.page, title="Why did the price move?", url_path="chain"),
        st.Page(contra.page, title="Contra trade", url_path="contra"),
        st.Page(units.page, title="Units needed", url_path="units"),
        st.Page(oilgas.page, title="US oil and gas ETFs", url_path="oilgas"),
    ],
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
