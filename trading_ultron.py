from datetime import datetime
import hashlib
import hmac
import json
import os
import time
from zoneinfo import ZoneInfo
import pandas as pd
import requests
import streamlit as st

st.set_page_config(page_title="T.R.A.D.I.G Automatico", layout="wide")

# --- ESTÉTICA DARK / STARK ---
st.markdown(
    """
    <style>
    .stApp {
        background-color: #0b1120;
        color: #e2e8f0;
    }
    .ultron-card {
        background: linear-gradient(145deg, #111827, #0f172a);
        border-radius: 12px;
        padding: 16px;
        margin-bottom: 10px;
    }
    .card-btc { border: 1.5px solid #f59e0b; box-shadow: 0 0 12px rgba(245, 158, 11, 0.15); }
    .card-eth { border: 1.5px solid #38bdf8; box-shadow: 0 0 12px rgba(56, 189, 248, 0.15); }
    .card-sol { border: 1.5px solid #a855f7; box-shadow: 0 0 12px rgba(168, 85, 247, 0.15); }
    .card-usdt { border: 1.5px solid #10b981; box-shadow: 0 0 12px rgba(16, 185, 129, 0.15); }
    .card-title { font-size: 0.9rem; font-weight: 700; letter-spacing: 0.04em; opacity: 0.9; }
    .card-price { font-size: 1.55rem; font-weight: 800; margin: 4px 0; color: #f8fafc; }
    .card-meta { font-size: 0.8rem; color: #94a3b8; }
    .log-box {
        background-color: #020617;
        border: 1px solid #1e293b;
        border-radius: 8px;
        padding: 12px;
        font-family: 'Courier New', monospace;
        font-size: 0.8rem;
        color: #38bdf8;
        max-height: 220px;
        overflow-y: auto;
        white-space: pre-wrap;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

DEPOSITOS_FILE = "depositos_buda.json"


def hora_chile() -> str:
    try:
        return datetime.now(ZoneInfo("America/Santiago")).strftime("%H:%M:%S")
    except Exception:
        return time.strftime("%H:%M:%S")


def fecha_hora_chile() -> str:
    try:
        return datetime.now(ZoneInfo("America/Santiago")).strftime("%Y-%m-%d %H:%M:%S")
    except Exception:
        return time.strftime("%Y-%m-%d %H:%M:%S")


def get_secret(name: str, default: str = "") -> str:
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except Exception:
        pass
    val = os.getenv(name, "")
    if val:
        return val
    try:
        return str(st.secrets.get(name, default))
    except Exception:
        return default


def obtener_todas_monedas_buda() -> dict:
    api_key = get_secret("BUDA_API_KEY")
    api_secret = get_secret("BUDA_API_SECRET")
    if not api_key or not api_secret:
        return {"ok": False, "mode": "DEMO", "error": "Faltan credenciales BUDA", "rows": []}
    try:
        url_path = "/api/v2/balances"
        nonce = str(int(time.time() * 1_000_000))
        mensaje = f"GET {url_path} {nonce}".encode("utf-8")
        firma = hmac.new(api_secret.encode("utf-8"), mensaje, hashlib.sha384).hexdigest()
        headers = {
            "X-SBTC-APIKEY": api_key,
            "X-SBTC-NONCE": nonce,
            "X-SBTC-SIGNATURE": firma,
        }
        resp = requests.get(f"https://www.buda.com{url_path}", headers=headers, timeout=12)
        if resp.status_code != 200:
            return {"ok": False, "mode": "ERROR", "error": f"HTTP {resp.status_code}", "rows": []}

        rows = []
        for b in resp.json().get("balances", []):
            moneda = str(b.get("id", "")).upper()
            avail = float(b.get("available_amount", ["0"])[0] or 0)
            total = float(b.get("amount", ["0"])[0] or 0)
            rows.append({
                "Moneda": moneda,
                "Disponible": avail,
                "En órdenes/Bloqueado": max(total - avail, 0.0),
                "Total": total,
            })
        rows.sort(key=lambda x: x["Total"], reverse=True)
        return {"ok": True, "mode": "LIVE_READ_ONLY", "rows": rows}
    except Exception as e:
        return {"ok": False, "mode": "ERROR", "error": str(e), "rows": []}


@st.cache_data(ttl=12)
def obtener_precio_buda(market: str) -> float | None:
    try:
        r = requests.get(f"https://www.buda.com/api/v2/markets/{market}/ticker", timeout=8)
        if r.status_code != 200:
            return None
        last_price = r.json().get("ticker", {}).get("last_price", [None])[0]
        return float(last_price) if last_price is not None else None
    except Exception:
        return None


def calcular_rsi(series: list[float], period: int = 14) -> float | None:
    if len(series) < 2:
        return None
    s = pd.Series(series, dtype=float)
    delta = s.diff().dropna()
    if delta.empty:
        return 50.0
    gain = delta.clip(lower=0).tail(period).mean()
    loss = (-delta.clip(upper=0)).tail(period).mean()
    if loss == 0:
        return 100.0 if gain > 0 else 50.0
    rs = gain / loss
    return 100.0 - (100.0 / (1.0 + rs))


def cargar_depositos_disco() -> list:
    if os.path.exists(DEPOSITOS_FILE):
        try:
            with open(DEPOSITOS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, list):
                    return data
        except Exception:
            pass
    return []


def guardar_depositos_disco(data: list):
    try:
        with open(DEPOSITOS_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def init_estado():
    if "hist_ultron" not in st.session_state:
        st.session_state.hist_ultron = []
    if "logs_ultron" not in st.session_state:
        st.session_state.logs_ultron = []
    if "depositos_buda" not in st.session_state:
        st.session_state.depositos_buda = cargar_depositos_disco()


init_estado()

# --- CABECERA ---
st.title("🛰️ T.R.A.D.I.G Automatico")
c_top1, c_top2, c_top3, c_top4, c_top5 = st.columns([2.2, 1, 1, 1, 1])
with c_top1:
    st.caption("Panel completo con indicadores en vivo · Hora Chile (Buin) · Separado de J.A.R.V.I.S.")
with c_top2:
    auto_rt = st.toggle("Auto (ON)", value=True)
with c_top3:
    seg = st.selectbox("Intervalo", [15, 30, 60], index=0, label_visibility="collapsed")
with c_top4:
    if st.button("Actualizar ahora", use_container_width=True):
        st.cache_data.clear()
        st.rerun()
with c_top5:
    if st.button("Limpiar historial", use_container_width=True):
        st.session_state.hist_ultron = []
        st.session_state.logs_ultron = []
        st.rerun()

# --- SALDOS BUDA ---
bal = obtener_todas_monedas_buda()
with st.expander("Todas las monedas de Buda", expanded=True):
    ocultar_ceros = st.checkbox("Ocultar saldos en 0", value=False)
    if bal["ok"]:
        st.success("BUDA: LIVE_READ_ONLY")
        df_bal = pd.DataFrame(bal["rows"])
        if ocultar_ceros and not df_bal.empty:
            df_bal = df_bal[df_bal["Total"] > 0]
        st.dataframe(df_bal, use_container_width=True, hide_index=True)
    elif bal["mode"] == "DEMO":
        st.warning("BUDA: SIN KEY (DEMO)")
    else:
        st.error(f"BUDA ERROR: {bal['error']}")

# --- CAPTURA DE PRECIOS EN VIVO ---
mercados = [
    ("BTC-CLP", "BTC / CLP", "card-btc"),
    ("ETH-CLP", "ETH / CLP", "card-eth"),
    ("SOL-CLP", "SOL / CLP", "card-sol"),
    ("USDT-CLP", "USDT / CLP", "card-usdt"),
]

ahora = hora_chile()
fila = {"hora": ahora}
log_parts = []

for code, _, _ in mercados:
    p = obtener_precio_buda(code)
    fila[code] = p

st.session_state.hist_ultron.append(fila)
st.session_state.hist_ultron = st.session_state.hist_ultron[-60:]

# --- TARJETAS CON INDICADORES Y GRÁFICOS ---
st.subheader("Mercados en tiempo real (RSI 14 · SMA 7 · Máx / Mín)")
cols = st.columns(4)

for i, (code, label, css_class) in enumerate(mercados):
    serie = [r[code] for r in st.session_state.hist_ultron if r.get(code) is not None]
    precio_act = fila.get(code)
    rsi = calcular_rsi(serie, 14)
    sma7 = float(pd.Series(serie).tail(7).mean()) if serie else None
    p_max = max(serie) if serie else None
    p_min = min(serie) if serie else None

    precio_str = f"${precio_act:,.0f} CLP" if precio_act is not None else "—"
    rsi_str = f"{rsi:.1f}" if rsi is not None else "—"
    sma_str = f"${sma7:,.0f}" if sma7 is not None else "—"
    max_str = f"${p_max:,.0f}" if p_max is not None else "—"
    min_str = f"${p_min:,.0f}" if p_min is not None else "—"

    if precio_act is not None:
        log_parts.append(f"{code.split('-')[0]}=${precio_act:,.0f} (RSI {rsi_str})")

    with cols[i]:
        st.markdown(
            f"""
            <div class="ultron-card {css_class}">
                <div class="card-title">{label}</div>
                <div class="card-price">{precio_str}</div>
                <div class="card-meta">RSI(14): <b>{rsi_str}</b> | SMA7: <b>{sma_str}</b></div>
                <div class="card-meta">Máx: {max_str} | Mín: {min_str}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        df_m = pd.DataFrame(
            [{"hora": r["hora"], code: r[code]} for r in st.session_state.hist_ultron if r.get(code) is not None]
        )
        if not df_m.empty:
            st.line_chart(df_m.set_index("hora")[[code]], height=170)

if log_parts:
    st.session_state.logs_ultron.insert(0, f"[{ahora}] " + " | ".join(log_parts))
    st.session_state.logs_ultron = st.session_state.logs_ultron[:40]

# --- CONSOLA DE LOGS Y CSV ---
st.subheader("Registro en vivo")
log_col, csv_col = st.columns([4, 1])
with log_col:
    texto_log = "\n".join(st.session_state.logs_ultron) if st.session_state.logs_ultron else "Esperando lecturas..."
    st.markdown(f'<div class="log-box">{texto_log}</div>', unsafe_allow_html=True)
with csv_col:
    df_hist = pd.DataFrame(st.session_state.hist_ultron)
    st.download_button(
        "Descargar CSV",
        data=df_hist.to_csv(index=False).encode("utf-8"),
        file_name="ultron_precios_buin.csv",
        mime="text/csv",
        use_container_width=True,
    )

# --- DEPÓSITO REALIZADO ---
st.divider()
st.subheader("Depósito realizado (sincronizable con J.A.R.V.I.S.)")
d1, d2, d3, d4, d5 = st.columns([1.1, 1.0, 1.6, 0.9, 0.9])
with d1:
    monto = st.number_input("Monto", min_value=0.0, step=1000.0, key="ultron_dep_monto")
with d2:
    moneda = st.selectbox("Moneda", ["CLP", "USDT", "BTC", "ETH", "SOL", "BCH"], key="ultron_dep_moneda")
with d3:
    ref = st.text_input("Referencia / Hash / Nota", placeholder="Ej: Transferencia Buda", key="ultron_dep_ref")
with d4:
    st.write("")
    st.write("")
    if st.button("Registrar", key="ultron_dep_btn", use_container_width=True) and monto > 0:
        st.session_state.depositos_buda.insert(0, {
            "fecha": fecha_hora_chile(),
            "origen": "ULTRON",
            "monto": monto,
            "moneda": moneda,
            "ref": ref.strip(),
        })
        guardar_depositos_disco(st.session_state.depositos_buda)
        st.rerun()
with d5:
    st.write("")
    st.write("")
    if st.button("Limpiar todo", key="ultron_dep_clear", use_container_width=True):
        st.session_state.depositos_buda = []
        guardar_depositos_disco([])
        st.rerun()

if st.session_state.depositos_buda:
    st.dataframe(pd.DataFrame(st.session_state.depositos_buda), use_container_width=True, hide_index=True)
    st.download_button(
        "Exportar depósitos (JSON) para J.A.R.V.I.S.",
        data=json.dumps(st.session_state.depositos_buda, ensure_ascii=False, indent=2),
        file_name="depositos_buda.json",
        mime="application/json",
    )
else:
    st.caption("Sin depósitos registrados aún.")

uploaded = st.file_uploader("Cargar depósitos JSON (desde J.A.R.V.I.S.)", type=["json"], key="ultron_ul_dep")
if uploaded is not None:
    try:
        data = json.load(uploaded)
        if isinstance(data, list):
            st.session_state.depositos_buda = data
            guardar_depositos_disco(data)
            st.success("Depósitos sincronizados y guardados.")
    except Exception as e:
        st.error(f"JSON inválido: {e}")

if auto_rt:
    time.sleep(seg)
    st.rerun()
