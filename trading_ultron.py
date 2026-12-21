from datetime import datetime, timedelta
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
COOLDOWN_MINUTOS = 12
MAX_PERDIDAS_SEGUIDAS = 2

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
        ".stApp{background:radial-gradient(circle at top right,#111827 0%,#070a10 55%,#05070c 100%);color:#e2e8f0;}"
        "div[data-testid='stSidebar']{background-color:#0b0f17;border-right:1px solid #1e293b;}"
        ".banner-box{background:linear-gradient(90deg,#1a1025 0%,#0f172a 55%,#0b192c 100%);border:1px solid #334155;border-left:4px solid #38bdf8;border-radius:12px;padding:14px 18px;margin-bottom:14px;box-shadow:0 0 24px rgba(56,189,248,0.08);}"
        ".kpi-card{background-color:#0f1420;border:1px solid #1e293b;border-top:3px solid #38bdf8;border-radius:10px;padding:11px 14px;margin-bottom:10px;box-shadow:0 4px 14px rgba(0,0,0,0.35);}"
        ".kpi-card-red{background-color:#1a1015;border:1px solid #4c1d24;border-top:3px solid #ef4444;border-radius:10px;padding:11px 14px;margin-bottom:10px;}"
        ".kpi-card-purple{background-color:#121024;border:1px solid #2e2658;border-top:3px solid #8b5cf6;border-radius:10px;padding:11px 14px;margin-bottom:10px;}"
        ".kpi-title{font-size:0.72rem;color:#94a3b8;font-weight:700;letter-spacing:0.06em;text-transform:uppercase;margin-bottom:4px;}"
        ".kpi-val{font-size:1.18rem;font-weight:800;color:#f8fafc;line-height:1.2;}"
        ".kpi-val-pos{font-size:1.18rem;font-weight:800;color:#34d399;line-height:1.2;}"
        ".kpi-val-neg{font-size:1.18rem;font-weight:800;color:#f87171;line-height:1.2;}"
        ".kpi-sub{font-size:0.72rem;color:#94a3b8;font-weight:600;margin-top:4px;}"
        ".card-panel{background-color:#0e131e;border:1px solid #1e293b;border-radius:11px;padding:14px 16px;margin-bottom:12px;}"
        ".badge-ok{display:inline-block;background-color:#064e3b;color:#34d399;border:1px solid #10b981;border-radius:6px;padding:2px 8px;font-size:0.7rem;font-weight:700;margin-right:4px;margin-bottom:4px;}"
        ".badge-warn{display:inline-block;background-color:#451a03;
