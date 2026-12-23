import hashlib
import hmac
import json
import os
import time
import pandas as pd
import requests
import streamlit as st

st.set_page_config(page_title="Trading Ultron — Nodo Buin", layout="wide")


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
        return {
            "ok": False,
            "mode": "DEMO",
            "error": "Faltan BUDA_API_KEY o BUDA_API_SECRET",
            "rows": [],
        }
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


@st.cache_data(ttl=15)
def obtener_precio_buda(market: str) -> float | None:
    try:
        r = requests.get(f"https://www.buda.com/api/v2/markets/{market}/ticker", timeout=8)
        if r.status_code != 200:
            return None
        last_price = r.json().get("ticker", {}).get("last_price", [None])[0]
        return float(last_price) if last_price is not None else None
    except Exception:
        return None


def init_depositos():
    if "depositos_buda" not in st.session_state:
        st.session_state.depositos_buda = []


def panel_deposito_realizado(prefijo: str):
    init_depositos()
    st.subheader("Depósito realizado")
    c1, c2, c3, c4 = st.columns([1.2, 1.2, 1.6, 1])
    with c1:
        monto = st.number_input("Monto", min_value=0.0, step=1000.0, key=f"{prefijo}_dep_monto")
    with c2:
        moneda = st.selectbox("Moneda", ["CLP", "USDT", "BTC", "ETH", "SOL", "BCH"], key=f"{prefijo}_dep_moneda")
    with c3:
        ref = st.text_input("Referencia / Hash / Nota", placeholder="Ej: Transferencia Buda", key=f"{prefijo}_dep_ref")
    with c4:
        st.write("")
        st.write("")
        if st.button("Registrar", key=f"{prefijo}_dep_btn", use_container_width=True) and monto > 0:
            st.session_state.depositos_buda.insert(0, {
                "fecha": time.strftime("%Y-%m-%d %H:%M:%S"),
                "origen": prefijo,
                "monto": monto,
                "moneda": moneda,
                "ref": ref.strip(),
            })

    if st.session_state.depositos_buda:
        st.dataframe(pd.DataFrame(st.session_state.depositos_buda), use_container_width=True, hide_index=True)
        st.download_button(
            "Exportar depósitos (JSON) para el otro panel",
            data=json.dumps(st.session_state.depositos_buda, ensure_ascii=False, indent=2),
            file_name="depositos_buda.json",
            mime="application/json",
            key=f"{prefijo}_dl_dep",
        )
    else:
        st.caption("Sin depósitos registrados aún en esta sesión.")

    uploaded = st.file_uploader("Cargar depósitos JSON (sincronizar entre apps)", type=["json"], key=f"{prefijo}_ul_dep")
    if uploaded is not None:
        try:
            data = json.load(uploaded)
            if isinstance(data, list):
                st.session_state.depositos_buda = data
                st.success("Depósitos sincronizados.")
        except Exception as e:
            st.error(f"JSON inválido: {e}")


# --- UI TRADING ULTRON ---
st.title("🛰️ Trading Ultron — Nodo Buin (Read-Only)")
h1, h2, h3 = st.columns([2, 1, 1])
with h1:
    st.caption("App 2 de 2 · Separada de J.A.R.V.I.S.")
with h2:
    auto_rt = st.toggle("Auto-actualizar", value=True)
with h3:
    seg = st.selectbox("Segundos", [15, 30, 60], index=0, label_visibility="collapsed")

bal = obtener_todas_monedas_buda()
with st.expander("Todas las monedas de Buda", expanded=True):
    if bal["ok"]:
        st.success("BUDA: LIVE_READ_ONLY")
        st.dataframe(pd.DataFrame(bal["rows"]), use_container_width=True, hide_index=True)
    elif bal["mode"] == "DEMO":
        st.warning("BUDA: SIN KEY (DEMO)")
    else:
        st.error(f"BUDA ERROR: {bal['error']}")

st.subheader("Precios y gráficos en tiempo real (Buda.com)")
if "hist_ultron" not in st.session_state:
    st.session_state.hist_ultron = []

fila = {"hora": time.strftime("%H:%M:%S")}
g1, g2, g3 = st.columns(3)
for col, mercado, titulo in [
    (g1, "BTC-CLP", "BTC (CLP)"),
    (g2, "ETH-CLP", "ETH (CLP)"),
    (g3, "USDT-CLP", "USDT (CLP)"),
]:
    precio = obtener_precio_buda(mercado)
    fila[mercado] = precio
    with col:
        st.metric(titulo, f"${precio:,.0f}" if precio else "—")
        df_m = pd.DataFrame([r for r in st.session_state.hist_ultron if r.get(mercado) is not None])
        if not df_m.empty:
            st.line_chart(df_m.set_index("hora")[[mercado]], height=200)

st.session_state.hist_ultron.append(fila)
st.session_state.hist_ultron = st.session_state.hist_ultron[-30:]

panel_deposito_realizado("ULTRON")

if auto_rt:
    time.sleep(seg)
    st.rerun()
