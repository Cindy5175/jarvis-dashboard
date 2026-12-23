import os
import time
import hmac
import hashlib
import requests
import streamlit as st

st.set_page_config(page_title="J.A.R.V.I.S.", layout="wide")

st.title("⚡ J.A.R.V.I.S. — Online")
st.caption("Panel principal estabilizado")

def obtener_saldos_buda():
    api_key = ""
    api_secret = ""
    try:
        api_key = os.getenv("BUDA_API_KEY", "") or st.secrets.get("BUDA_API_KEY", "")
        api_secret = os.getenv("BUDA_API_SECRET", "") or st.secrets.get("BUDA_API_SECRET", "")
    except Exception:
        pass

    if not api_key or not api_secret:
        return {"ok": False, "mode": "DEMO", "error": "Faltan credenciales en Secrets"}

    try:
        url_path = "/api/v2/balances"
        nonce = str(int(time.time() * 1000000))
        mensaje = f"GET {url_path} {nonce}".encode("utf-8")
        firma = hmac.new(api_secret.encode("utf-8"), mensaje, hashlib.sha384).hexdigest()
        headers = {
            "X-SBTC-APIKEY": api_key,
            "X-SBTC-NONCE": nonce,
            "X-SBTC-SIGNATURE": firma,
        }
        resp = requests.get(f"https://www.buda.com{url_path}", headers=headers, timeout=10)
        if resp.status_code != 200:
            return {"ok": False, "mode": "ERROR", "error": f"HTTP {resp.status_code}"}

        saldos = {"CLP": 0.0, "SOL": 0.0}
        for item in resp.json().get("balances", []):
            m = item.get("id", "").upper()
            if m in saldos:
                saldos[m] = float(item.get("available_amount", ["0"])[0])
        return {"ok": True, "mode": "LIVE", "balances": saldos}
    except Exception as e:
        return {"ok": False, "mode": "ERROR", "error": str(e)}

with st.expander("Nodo Buin — Buda.com", expanded=True):
    res = obtener_saldos_buda()
    if res["ok"]:
        st.success("BUDA: LIVE_READ_ONLY")
        c1, c2 = st.columns(2)
        c1.metric("CLP Disponible", f"${res['balances']['CLP']:,.0f} CLP")
        c2.metric("SOL Disponible", f"{res['balances']['SOL']:.6f} SOL")
    elif res["mode"] == "DEMO":
        st.warning("BUDA: DEMO (sin keys cargadas)")
    else:
        st.error(f"BUDA ERROR: {res['error']}")
