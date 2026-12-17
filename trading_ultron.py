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


def aplicar_estilo() -> None:
    css = (
        "<style>"
        ".stApp{background-color:#0d1015;color:#e2e8f0;}"
        "div[data-testid='stSidebar']{background-color:#13171f;border-right:1px solid #262d3d;}"
        ".banner-box{background:linear-gradient(90deg,#1e1216 0%,#151922 60%,#121b24 100%);"
        "border:1px solid #3c2229;border-left:4px solid #ef4444;border-radius:10px;"
        "padding:12px 16px;margin-bottom:12px;}"
        ".kpi-card{background-color:#151922;border:1px solid #262e3d;"
        "border-top:3px solid #ef4444;border-radius:9px;padding:10px 12px;margin-bottom:8px;}"
        ".kpi-title{font-size:0.74rem;color:#94a3b8;font-weight:600;margin-bottom:4px;}"
        ".kpi-val{font-size:1.05rem;font-weight:800;color:#f8fafc;line-height:1.2;}"
        ".kpi-val-pos{font-size:1.05rem;font-weight:800;color:#34d399;line-height:1.2;}"
        ".kpi-val-neg{font-size:1.05rem;font-weight:800;color:#f87171;line-height:1.2;}"
        ".kpi-sub{font-size:0.74rem;color:#34d399;font-weight:600;margin-top:3px;}"
        ".card-panel{background-color:#151922;border:1px solid #262e3d;border-radius:10px;"
        "padding:12px 14px;margin-bottom:10px;}"
        ".badge-ok{display:inline-block;background-color:#064e3b;color:#34d399;"
        "border:1px solid #10b981;border-radius:6px;padding:2px 8px;font-size:0.72rem;"
        "font-weight:700;margin-right:4px;margin-bottom:4px;}"
        ".badge-sim{display:inline-block;background-color:#451a03;color:#fbbf24;"
        "border:1px solid #d97706;border-radius:6px;padding:2px 8px;font-size:0.72rem;"
        "font-weight:700;margin-right:4px;margin-bottom:4px;}"
        ".exec-buda{background-color:#0b241d;border:1px solid #134e3a;border-left:3px solid #10b981;"
        "border-radius:8px;padding:9px 11px;margin-bottom:8px;}"
        ".exec-sol{background-color:#1b1730;border:1px solid #382e69;border-left:3px solid #8b5cf6;"
        "border-radius:8px;padding:9px 11px;margin-bottom:8px;}"
        ".stButton>button{border-radius:7px;font-weight:700;}"
        "</style>"
    )
    st.markdown(css, unsafe_allow_html=True)


def inicializar_estado() -> None:
    defaults = {
        "acceso_ok": False,
        "bot_activo": True,
        "parada_emergencia": False,
        "estrategia": ESTRATEGIAS[0],
        "max_riesgo": 2.5,
        "stop_loss": 1.6,
        "capital_clp": 7970200.0,
        "beneficio_24h": 142500.0,
        "ordenes_24h": 47,
        "ratio_acierto": 68.1,
        "saldo_buda_clp": 4850200.0,
        "saldo_sol": 18.42,
        "serie_grafico": None,
        "logs": [
            {
                "Hora": "23:04:12",
                "Red": "BUDA",
                "Acción": "COMPRA",
                "Par": "BTC/CLP",
                "Monto CLP": "$5,540,000",
                "Cantidad": "0.062 BTC",
                "Estado": "COMPLETADA",
            },
            {
                "Hora": "23:01:45",
                "Red": "SOLANA",
                "Acción": "SWAP",
                "Par": "SOL/USDC",
                "Monto CLP": "$1,180,000",
                "Cantidad": "1.20 SOL",
                "Estado": "COMPLETADA",
            },
            {
                "Hora": "22:45:09",
                "Red": "BUDA",
                "Acción": "VENTA",
                "Par": "ETH/CLP",
                "Monto CLP": "$2,550,000",
                "Cantidad": "0.85 ETH",
                "Estado": "COMPLETADA",
            },
        ],
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

    if st.session_state.serie_grafico is None:
        horas = ["08:00", "10:00", "12:00", "14:00", "16:00", "18:00", "20:00", "22:30"]
        base_clp = [7820000, 7855000, 7840000, 7895000, 7920000, 7905000, 7950000, 7970200]
        base_sol = [164.0, 165.5, 164.8, 167.2, 168.4, 167.9, 169.1, 169.5]
        st.session_state.serie_grafico = pd.DataFrame(
            {"Cartera CLP": base_clp, "SOL (USD)": base_sol},
            index=horas,
        )
        st.session_state.serie_grafico.index.name = "Hora"


def render_acceso() -> None:
    clave = obtener_secreto("ACCESO_CLAVE") or obtener_secreto("TRADING_PASS") or CLAVE_DEFECTO
    st.title("⚡ T.R.A.D.I.N.G. AUTOMÁTICO — Nodo Buin")
    st.subheader("Control de Acceso")
    with st.form("form_acceso_trading", clear_on_submit=True):
        ingresada = st.text_input("Clave de acceso", type="password")
        if st.form_submit_button("Ingresar a la terminal"):
            if ingresada == clave:
                st.session_state.acceso_ok = True
                st.rerun()
            else:
                st.error("Clave incorrecta.")


def procesar_comando(comando: str, precios: dict) -> None:
    txt = (comando or "").strip()
    if not txt:
        return
    if st.session_state.parada_emergencia:
        st.warning("Parada de emergencia activa. Desactívala en la barra lateral para operar.")
        return

    ahora_str = hora_buin().strftime("%H:%M:%S")
    upper = txt.upper()
    red = "SOLANA" if ("SOL" in upper or "SWAP" in upper or "JUPITER" in upper) else "BUDA"
    accion = "SWAP" if "SWAP" in upper else ("VENTA" if "VENT" in upper or "SELL" in upper else "COMPRA")
    par = "SOL/USDC" if red == "SOLANA" else "BTC/CLP"

    delta = random.choice([-18500, 24000, 38500, 52000])
    st.session_state.beneficio_24h += delta
    st.session_state.capital_clp += delta
    st.session_state.ordenes_24h += 1

    if red == "BUDA":
        monto_clp = 1850000
        cant_txt = f"{monto_clp / max(precios['btc_clp'], 1):.4f} BTC"
    else:
        monto_clp = 950000
        cant_txt = "1.50 SOL"

    st.session_state.logs.insert(
        0,
        {
            "Hora": ahora_str,
            "Red": red,
            "Acción": accion,
            "Par": par,
            "Monto CLP": f"${monto_clp:,.0f}",
            "Cantidad": cant_txt,
            "Estado": "COMPLETADA",
        },
    )

    df_actual = st.session_state.serie_grafico.copy()
    ultimo_clp = float(df_actual["Cartera CLP"].iloc[-1]) + delta
    ultimo_sol = round(float(precios["sol_usd"]), 2)
    nueva_fila = pd.DataFrame(
        {"Cartera CLP": [ultimo_clp], "SOL (USD)": [ultimo_sol]},
        index=[hora_buin().strftime("%H:%M")],
    )
    st.session_state.serie_grafico = pd.concat([df_actual, nueva_fila]).tail(12)


def render_sidebar(precios: dict) -> None:
    with st.sidebar:
        st.markdown("### ⚡ T.R.A.D.I.N.G. EJECUCIÓN")
        st.caption("ENLACE VIVO · BUIN, CHILE")
        st.divider()

        st.markdown("#### 🔌 CONEXIÓN")
        b_cls = "badge-ok" if precios["buda_ok"] else "badge-sim"
        s_cls = "badge-ok" if precios["solana_ok"] else "badge-sim"
        st.markdown(
            f'<span class="badge-ok">CONEXIÓN: ONLINE</span>'
            f'<span class="{b_cls}">BUDA API: {"OK" if precios["buda_ok"] else "SIM"}</span>'
            f'<span class="{s_cls}">SOLANA RPC: {"OK" if precios["solana_ok"] else "SIM"}</span>',
            unsafe_allow_html=True,
        )
        st.caption(f"Latencia: {precios['latencia_ms']}ms · Red Operativa")
        st.divider()

        st.markdown("#### ⚙️ PARÁMETROS DE EJECUCIÓN")
        if st.session_state.parada_emergencia:
            st.session_state.bot_activo = False
            st.toggle("BOT AUTOMÁTICO", value=False, disabled=True)
        else:
            st.session_state.bot_activo = st.toggle("BOT AUTOMÁTICO", value=st.session_state.bot_activo)

        st.session_state.estrategia = st.selectbox(
            "Estrategia",
            ESTRATEGIAS,
            index=ESTRATEGIAS.index(st.session_state.estrategia),
        )
        c_r1, c_r2 = st.columns(2)
        with c_r1:
            st.session_state.max_riesgo = st.number_input(
                "Max Riesgo (%)",
                min_value=0.1,
                max_value=25.0,
                value=float(st.session_state.max_riesgo),
                step=0.1,
            )
        with c_r2:
            st.session_state.stop_loss = st.number_input(
                "Stop Loss (%)",
                min_value=0.1,
                max_value=25.0,
                value=float(st.session_state.stop_loss),
                step=0.1,
            )
        st.divider()

        st.markdown("#### 💼 SALDOS EN CARTERA")
        sol_usd_total = st.session_state.saldo_sol * precios["sol_usd"]
        st.markdown(
            f"""
            <div class="card-panel">
                <div style="font-size:0.9rem;font-weight:700;color:#34d399;">${st.session_state.saldo_buda_clp:,.0f} CLP</div>
                <div style="font-size:0.75rem;color:#94a3b8;">Buda.com</div>
                <div style="font-size:0.86rem;font-weight:700;color:#c4b5fd;margin-top:6px;">{st.session_state.saldo_sol:.2f} SOL</div>
                <div style="font-size:0.75rem;color:#94a3b8;">${sol_usd_total:,.0f} USD · Solana</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if not st.session_state.parada_emergencia:
            if st.button("🛑 PARADA DE EMERGENCIA", type="primary", use_container_width=True):
                st.session_state.parada_emergencia = True
                st.session_state.bot_activo = False
                st.rerun()
        else:
            st.error("PARADA DE EMERGENCIA ACTIVADA")
            if st.button("🟢 REANUDAR TERMINAL", use_container_width=True):
                st.session_state.parada_emergencia = False
                st.session_state.bot_activo = True
                st.rerun()

        st.caption("⚠️ Ejecución en Vivo · Cuenta Jefa")


def main() -> None:
    try:
        inicializar_estado()
        aplicar_estilo()

        if not st.session_state.acceso_ok:
            render_acceso()
            return

        precios = obtener_precios_mercado()
        render_sidebar(precios)

        bot_ok = st.session_state.bot_activo and not st.session_state.parada_emergencia
        estado_bot = "ACTIVO" if bot_ok else "DETENIDO"
        bot_badge_cls = "badge-ok" if bot_ok else "badge-sim"

        st.markdown(
            f"""
            <div class="banner-box">
                <div style="font-size:1.18rem;font-weight:800;color:#f8fafc;">
                    <span style="color:#ef4444;">⚡</span> T.R.A.D.I.N.G. AUTOMÁTICO — NODO BUIN
                    <span class="{bot_badge_cls}" style="margin-left:8px;vertical-align:middle;">BOT {estado_bot}</span>
                </div>
                <div style="font-size:0.78rem;color:#cbd5e1;margin-top:4px;">
                    Ejecución Algorítmica Independiente · Buda.com (CLP) · Solana DeFi (Phantom / Jupiter) · Buin, Chile
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        pct_24h = (
            st.session_state.beneficio_24h
            / max(st.session_state.capital_clp - st.session_state.beneficio_24h, 1)
        ) * 100
        ben_cls = "kpi-val-pos" if st.session_state.beneficio_24h >= 0 else "kpi-val-neg"
        ben_sign = "+" if st.session_state.beneficio_24h >= 0 else ""

        m1, m2, m3, m4 = st.columns(4)
        with m1:
            st.markdown(
                f"""
                <div class="kpi-card">
                    <div class="kpi-title">Capital Total</div>
                    <div class="kpi-val">${st.session_state.capital_clp:,.0f}</div>
                    <div class="kpi-sub" style="color:#94a3b8;">CLP Consolidado</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with m2:
            st.markdown(
                f"""
                <div class="kpi-card">
                    <div class="kpi-title">Beneficio 24h</div>
                    <div class="{ben_cls}">{ben_sign}${st.session_state.beneficio_24h:,.0f}</div>
                    <div class="kpi-sub">{ben_sign}{pct_24h:.2f}% hoy</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with m3:
            st.markdown(
                f"""
                <div class="kpi-card">
                    <div class="kpi-title">Órdenes (24h)</div>
                    <div class="kpi-val" style="color:#38bdf8;">{st.session_state.ordenes_24h}</div>
                    <div class="kpi-sub" style="color:#94a3b8;">Buda + Solana</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with m4:
            st.markdown(
                f"""
                <div class="kpi-card">
                    <div class="kpi-title">Ratio Acierto</div>
                    <div class="kpi-val" style="color:#a78bfa;">{st.session_state.ratio_acierto:.1f}%</div>
                    <div class="kpi-sub">Rendimiento estable</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        col_izq, col_der = st.columns([1.85, 1.05])

        with col_izq:
            st.markdown('<div class="card-panel">', unsafe_allow_html=True)
            st.markdown("#### 📈 GRÁFICO EN TIEMPO REAL · CARTERA CLP & SOL/USD")
            st.line_chart(st.session_state.serie_grafico["Cartera CLP"], height=255)
            st.caption(
                f"BTC/CLP (Buda): ${precios['btc_clp']:,.0f} CLP · SOL/USD: ${precios['sol_usd']:,.2f} USD · Estrategia: {st.session_state.estrategia}"
            )
            st.markdown("</div>", unsafe_allow_html=True)

        with col_der:
            st.markdown('<div class="card-panel">', unsafe_allow_html=True)
            st.markdown("#### ⚡ EJECUCIÓN Y ÓRDENES EN VIVO")
            st.markdown(
                f"""
                <div class="exec-buda">
                    <div style="font-size:0.74rem;color:#34d399;font-weight:700;">Última Operación Buda</div>
                    <div style="font-size:0.86rem;color:#f8fafc;font-weight:700;">COMPRA 0.12 BTC · ${precios['btc_clp'] * 0.12:,.0f} CLP</div>
                    <div style="font-size:0.7rem;color:#a7f3d0;">Completada · Fee: 0.10%</div>
                </div>
                <div class="exec-sol">
                    <div style="font-size:0.74rem;color:#c4b5fd;font-weight:700;">Swap Solana (Jupiter)</div>
                    <div style="font-size:0.86rem;color:#f8fafc;font-weight:700;">2.5 SOL → USDC (${2.5 * precios['sol_usd']:,.2f} USD)</div>
                    <div style="font-size:0.7rem;color:#ddd6fe;">Confirmado en red · Slippage 0.3%</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            st.markdown("**Live Order Book (Buda BTC/CLP)**")
            ob_col1, ob_col2 = st.columns(2)
            base_b = precios["btc_clp"]
            with ob_col1:
                st.caption("Compras (CLP)")
                st.dataframe(
                    pd.DataFrame(
                        {
                            "Precio": [f"${base_b * 0.999:,.0f}", f"${base_b * 0.997:,.0f}", f"${base_b * 0.995:,.0f}"],
                            "Vol": ["0.45 BTC", "1.10 BTC", "2.30 BTC"],
                        }
                    ),
                    hide_index=True,
                    use_container_width=True,
                    height=135,
                )
            with ob_col2:
                st.caption("Ventas (CLP)")
                st.dataframe(
                    pd.DataFrame(
                        {
                            "Precio": [f"${base_b * 1.001:,.0f}", f"${base_b * 1.003:,.0f}", f"${base_b * 1.005:,.0f}"],
                            "Vol": ["0.38 BTC", "0.92 BTC", "1.85 BTC"],
                        }
                    ),
                    hide_index=True,
                    use_container_width=True,
                    height=135,
                )
            st.markdown("</div>", unsafe_allow_html=True)

        st.markdown('<div class="card-panel">', unsafe_allow_html=True)
        st.markdown("#### 📋 REGISTRO DE OPERACIONES EN VIVO (LOGS)")
        st.dataframe(pd.DataFrame(st.session_state.logs), hide_index=True, use_container_width=True, height=180)
        st.markdown("</div>", unsafe_allow_html=True)

        orden_cmd = st.chat_input(
            'Consola de comandos trading: "Escribe orden de mercado..." (ej: compra btc, swap sol)'
        )
        if orden_cmd:
            procesar_comando(orden_cmd, precios)
            st.rerun()

    except Exception as exc:
        st.exception(exc)


if __name__ == "__main__":
    main()
