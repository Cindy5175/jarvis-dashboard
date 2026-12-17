from datetime import datetime
import os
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
    btc_clp = 0.0
    sol_usd = 0.0
    latencia_ms = 0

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
        "btc_clp": btc_clp,
        "sol_usd": sol_usd,
        "buda_ok": btc_clp > 0,
        "solana_ok": sol_usd > 0,
        "latencia_ms": latencia_ms,
    }


def aplicar_estilo() -> None:
    css = (
        "<style>"
        ".stApp{background-color:#0d1015;color:#e2e8f0;}"
        "div[data-testid='stSidebar']{background-color:#13171f;border-right:1px solid #262d3d;}"
        ".banner-box{background:linear-gradient(90deg,#1e1216 0%,#151922 60%,#121b24 100%);border:1px solid #3c2229;border-left:4px solid #ef4444;border-radius:10px;padding:12px 16px;margin-bottom:12px;}"
        ".kpi-card{background-color:#151922;border:1px solid #262e3d;border-top:3px solid #ef4444;border-radius:9px;padding:10px 12px;margin-bottom:8px;}"
        ".kpi-title{font-size:0.74rem;color:#94a3b8;font-weight:600;margin-bottom:4px;}"
        ".kpi-val{font-size:1.05rem;font-weight:800;color:#f8fafc;line-height:1.2;}"
        ".kpi-val-pos{font-size:1.05rem;font-weight:800;color:#34d399;line-height:1.2;}"
        ".kpi-val-neg{font-size:1.05rem;font-weight:800;color:#f87171;line-height:1.2;}"
        ".kpi-sub{font-size:0.74rem;color:#34d399;font-weight:600;margin-top:3px;}"
        ".card-panel{background-color:#151922;border:1px solid #262e3d;border-radius:10px;padding:12px 14px;margin-bottom:10px;}"
        ".badge-ok{display:inline-block;background-color:#064e3b;color:#34d399;border:1px solid #10b981;border-radius:6px;padding:2px 8px;font-size:0.72rem;font-weight:700;margin-right:4px;margin-bottom:4px;}"
        ".badge-sim{display:inline-block;background-color:#451a03;color:#fbbf24;border:1px solid #d97706;border-radius:6px;padding:2px 8px;font-size:0.72rem;font-weight:700;margin-right:4px;margin-bottom:4px;}"
        ".exec-buda{background-color:#0b241d;border:1px solid #134e3a;border-left:3px solid #10b981;border-radius:8px;padding:9px 11px;margin-bottom:8px;}"
        ".exec-sol{background-color:#1b1730;border:1px solid #382e69;border-left:3px solid #8b5cf6;border-radius:8px;padding:9px 11px;margin-bottom:8px;}"
        ".stButton>button{border-radius:7px;font-weight:700;}"
        "</style>"
    )
    st.markdown(css, unsafe_allow_html=True)

