import hmac
import json
import os
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="U.L.T.R.O.N IA // NODO BUIN",
    layout="wide",
    initial_sidebar_state="expanded",
)

TZ_BUIN = timezone(timedelta(hours=-3))

PALETAS_METALICAS = {
    "Rojo Metálico": {
        "bg_main": "linear-gradient(160deg, #2a090c 0%, #160507 55%, #0d0304 100%)",
        "bg_side": "linear-gradient(180deg, #330b0f 0%, #140406 100%)",
        "hdr_bg": "linear-gradient(90deg, #470e14 0%, #24070a 70%, #140406 100%)",
