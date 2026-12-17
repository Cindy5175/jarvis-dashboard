from datetime import datetime
import os
import random
from zoneinfo import ZoneInfo
import pandas as pd
import requests
import streamlit as st

st.set_page_config(
    page_title="T.R.A.D.I.N.G. AUTOMÁTICO — Nodo Buin",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

TZ_BUIN = ZoneInfo("America/Santiago")
CLAVE_DEFECTO = "lajefa"

ESTRATEGIAS = [
    "Arbitraje / Trend Following",
    "Grid CLP / BTC",
    "Momentum Solana / USDC",
    "Scalping Conservador",
]


def obtener_secreto(nombre: str, defecto: str = "") -> str:
    try:
        if nombre in st.secrets and st.secrets[nombre] is not None:
            return str(st.secrets[nombre]).strip().strip('"').strip("'")
    except Exception:
        pass
    return str(os.getenv(nombre, defecto) or "").strip().strip('"').strip("'")


def hora_buin() -> datetime:
    try:
        return datetime.now(TZ_BUIN)
    except Exception:
        return datetime.now()


@st.cache_data(ttl=25, show_spinner=False)
def obtener_precios_mercado() -> dict:
    btc_clp = None
    sol_usd = None
    latencia_ms = None

    try:
        t0 = datetime.now()
        r = requests.get("https://www.buda.com/api/v2/markets/btc-clp/ticker", timeout=3.5)
        latencia_ms = int((datetime.now() - t0).total_seconds() * 1000)
        if r.status_code == 200:
            last_price = ((r.json().get("ticker") or {}).get("last_price") or [None])[0]
            if last_price is not None:
                btc_clp = float(last_price)
    except Exception:
        pass

    try:
        r2 = requests.get("https://api.binance.com/api/v3/ticker/price?symbol=SOLUSDT", timeout=3.5)
        if r2.status_code == 200 and r2.json().get("price") is not None:
            sol_usd = float(r2.json()["price"])
    except Exception:
        pass

    return {
        "btc_clp": btc_clp if btc_clp else 88450000.0,
        "sol_usd": sol_usd if sol_usd else 169.50,
        "buda_ok": btc_clp is not None,
        "solana_ok": sol_usd is not None,
        "latencia_ms": latencia_ms if latencia_ms is not None else 38,
    }


def aplicar_estilo_terminal() -> None:
