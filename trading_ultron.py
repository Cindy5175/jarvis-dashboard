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
    css = (
        "</style>"
        ".stApp{background-color:#0d1015;color:#e2e8f0;}"
        "div[data-testid='stSidebar']{background-color:#13171f;border-right:1px solid #262d3d;}"
        "div[data-testid='metric-container']{background-color:#151922;border:1px solid #272e3f;"
        "border-left:3px solid #ef4444;border-radius:8px;padding:10px 14px;}"
        ".panel-card{background-color:#151922;border:1px solid #272e3f;border-radius:10px;"
        "padding:14px 16px;margin-bottom:12px;}"
        ".banner-trading{background:linear-gradient(90deg,#1b1418 0%,#151922 65%,#1c1215 100%);"
        "border:1px solid #3b2329;border-left:4px solid #ef4444;border-radius:10px;"
        "padding:12px 18px;margin-bottom:14px;}"
        ".badge-ok{display:inline-block;background-color:#064e3b;color:#34d399;"
        "border:1px solid #10b981;border-radius:6px;padding:3px 9px;font-size:0.75rem;"
        "font-weight:700;margin-right:6px;}"
        ".badge-warn{display:inline-block;background-color:#451a03;color:#fbbf24;"
        "border:1px solid #d97706;border-radius:6px;padding:3px 9px;font-size:0.75rem;"
        "font-weight:700;margin-right:6px;}"
        ".exec-box-buy{background-color:#0b241d;border:1px solid #134e3a;border-radius:8px;"
        "padding:10px 12px;margin-bottom:8px;}"
        ".exec-box-swap{background-color:#1b1730;border:1px solid #382e69;border-radius:8px;"
        "padding:10px 12px;margin-bottom:8px;}"
        ".stButton>button{border-radius:7px;font-weight:700;}"
        "</style>"
     )
    st.markdown(css, unsafe_allow_html=True)
   if __name__ == "__main__":
    main()
 




