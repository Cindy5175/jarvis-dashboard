import os
import time
import hmac
import hashlib
import base64
import requests
import streamlit as st

def obtener_saldos_buda():
    """
    Consulta saldos reales de solo lectura en Buda.com (CLP y SOL).
    Lee credenciales desde st.secrets (Streamlit Cloud) o variables/.env (local).
    """
    # 1. Cargar .env local si existe (sin fallar si no está python-dotenv)
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except Exception:
        pass

    api_key = os.getenv("BUDA_API_KEY") or st.secrets.get("BUDA_API_KEY", "")
    api_secret = os.getenv("BUDA_API_SECRET") or st.secrets.get("BUDA_API_SECRET", "")

    if not api_key or not api_secret:
        return {"ok": False, "mode": "DEMO", "error": "Faltan BUDA_API_KEY o BUDA_API_SECRET"}

    try:
        # 2. Preparar firma HMAC-SHA384 exigida por Buda.com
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
            return {"ok": False, "mode": "ERROR", "error": f"HTTP {resp.status_code}: {resp.text}"}

        data = resp.json().get("balances", [])
        saldos = {"CLP": 0.0, "SOL": 0.0}
        for item in data:
            moneda = item.get("id", "").upper()
            if moneda in saldos:
                # available_amount viene como ["monto", "MONEDA"]
                saldos[moneda] = float(item.get("available_amount", ["0"])[0])

        return {"ok": True, "mode": "LIVE_READ_ONLY", "balances": saldos}
    except Exception as e:
        return {"ok": False, "mode": "ERROR", "error": str(e)}


# --- BLOQUE VISUAL PARA TU NODO BUIN EN STREAMLIT ---
def mostrar_panel_buda():
    res = obtener_saldos_buda()
    if res["ok"]:
        st.success("BUDA: LIVE_READ_ONLY")
        c1, c2 = st.columns(2)
        c1.metric("CLP Disponible", f"${res['balances']['CLP']:,.0f} CLP")
        c2.metric("SOL Disponible", f"{res['balances']['SOL']:.6f} SOL")
    elif res["mode"] == "DEMO":
        st.warning("BUDA: SIN KEY (DEMO)")
        st.caption(res["error"])
    else:
        st.error(f"BUDA: {res['mode']}")
        st.caption(res["error"])
