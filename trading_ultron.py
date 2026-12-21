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
        ".badge-warn{display:inline-block;background-color:#451a03;color:#fbbf24;border:1px solid #d97706;border-radius:6px;padding:2px 8px;font-size:0.7rem;font-weight:700;margin-right:4px;margin-bottom:4px;}"
        ".badge-cool{display:inline-block;background-color:#3b0764;color:#e9d5ff;border:1px solid #a855f7;border-radius:6px;padding:2px 8px;font-size:0.7rem;font-weight:700;margin-right:4px;margin-bottom:4px;}"
        ".badge-err{display:inline-block;background-color:#450a0a;color:#fca5a5;border:1px solid #ef4444;border-radius:6px;padding:2px 8px;font-size:0.7rem;font-weight:700;margin-right:4px;margin-bottom:4px;}"
        ".exec-buda{background-color:#082019;border:1px solid #134e3a;border-left:3px solid #10b981;border-radius:8px;padding:10px 12px;margin-bottom:8px;}"
        ".exec-sol{background-color:#16122b;border:1px solid #382e69;border-left:3px solid #8b5cf6;border-radius:8px;padding:10px 12px;margin-bottom:8px;}"
        ".branch-row{display:flex;justify-content:space-between;align-items:center;background:#111827;border:1px solid #1f2937;border-radius:8px;padding:7px 10px;margin-bottom:6px;font-size:0.78rem;}"
        ".cooldown-box{background:linear-gradient(90deg,#2e1065 0%,#1e1b4b 100%);border:1px solid #8b5cf6;border-radius:9px;padding:10px 14px;margin-bottom:12px;color:#e9d5ff;}"
        ".stButton>button{border-radius:7px;font-weight:700;}"
        "</style>"
    )
    st.markdown(css, unsafe_allow_html=True)


def inicializar_estado() -> None:
    defaults = {
        "acceso_ok": False,
        "bot_activo": False,
        "parada_emergencia": False,
        "modo_demo": False,
        "estrategia": ESTRATEGIAS[0],
        "max_riesgo": 1.0,
        "stop_loss": 2.0,
        "logs_reales": [],
        "perdidas_seguidas": 0,
        "cooldown_hasta": None,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


def cooldown_restante() -> int:
    hasta = st.session_state.cooldown_hasta
    if hasta is None:
        return 0
    restante = int((hasta - hora_buin()).total_seconds())
    if restante <= 0:
        st.session_state.cooldown_hasta = None
        st.session_state.perdidas_seguidas = 0
        return 0
    return restante


def registrar_resultado_racha(fue_perdida: bool) -> None:
    if fue_perdida:
        st.session_state.perdidas_seguidas += 1
        if st.session_state.perdidas_seguidas >= MAX_PERDIDAS_SEGUIDAS:
            st.session_state.cooldown_hasta = hora_buin() + timedelta(minutes=COOLDOWN_MINUTOS)
            st.session_state.bot_activo = False
    else:
        st.session_state.perdidas_seguidas = 0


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


def obtener_datos_vista(precios: dict) -> dict:
    if st.session_state.modo_demo:
        horas = ["08:00", "10:00", "12:00", "14:00", "16:00", "18:00", "20:00", "22:30"]
        df = pd.DataFrame(
            {"Cartera CLP": [7820000, 7855000, 7840000, 7895000, 7920000, 7905000, 7950000, 7970200]},
            index=horas,
        )
        df.index.name = "Hora"
        return {
            "capital_clp": 7970200.0,
            "beneficio_24h": 142500.0,
            "pct_24h": 1.82,
            "ordenes_24h": 23,
            "ratio_acierto": 78.3,
            "saldo_buda_clp": 4850200.0,
            "saldo_sol": 18.42,
            "serie": df,
            "logs": [
                {"Hora": "23:04:12", "Red": "BUDA", "Acción": "COMPRA", "Par": "BTC/CLP", "Monto CLP": "$5,540,000", "Cantidad": "0.062 BTC", "Estado": "DEMO OK"},
                {"Hora": "23:01:45", "Red": "SOLANA", "Acción": "SWAP", "Par": "SOL/USDC", "Monto CLP": "$1,180,000", "Cantidad": "1.20 SOL", "Estado": "DEMO OK"},
                {"Hora": "22:45:09", "Red": "BUDA", "Acción": "VENTA", "Par": "ETH/CLP", "Monto CLP": "$2,550,000", "Cantidad": "0.85 ETH", "Estado": "DEMO LOSS"},
            ],
            "buda_linea": f"COMPRA 0.12 BTC · ${precios['btc_clp'] * 0.12:,.0f} CLP" if precios["btc_clp"] > 0 else "COMPRA 0.12 BTC · $0 CLP",
            "buda_sub": "Vista previa (DEMO)",
            "sol_linea": f"2.5 SOL → USDC (${2.5 * precios['sol_usd']:,.2f} USD)" if precios["sol_usd"] > 0 else "2.5 SOL → USDC ($0.00 USD)",
            "sol_sub": "Vista previa (DEMO)",
            "vol_ob": ["0.45 BTC", "1.10 BTC", "2.30 BTC"],
            "ramas": [
                {"nombre": "Arbitraje / Trend", "win": "78.3%", "estado": "ACTIVA"},
                {"nombre": "Grid CLP / BTC", "win": "71.0%", "estado": "ACTIVA"},
                {"nombre": "Momentum SOL", "win": "66.7%", "estado": "ESPERA"},
                {"nombre": "Scalping Cons.", "win": "54.2%", "estado": "ESPERA"},
            ],
        }

    df_cero = pd.DataFrame({"Cartera CLP": [0.0, 0.0]}, index=["00:00", "Ahora"])
    df_cero.index.name = "Hora"
    return {
        "capital_clp": 0.0,
        "beneficio_24h": 0.0,
        "pct_24h": 0.0,
        "ordenes_24h": len(st.session_state.logs_reales),
        "ratio_acierto": 0.0,
        "saldo_buda_clp": 0.0,
        "saldo_sol": 0.0,
        "serie": df_cero,
        "logs": st.session_state.logs_reales,
        "buda_linea": "Sin operaciones · $0 CLP",
        "buda_sub": "En espera de depósito",
        "sol_linea": "0 SOL → USDC ($0.00 USD)",
        "sol_sub": "En espera de depósito",
        "vol_ob": ["0 BTC", "0 BTC", "0 BTC"],
        "ramas": [
            {"nombre": "Arbitraje / Trend", "win": "0.0%", "estado": "ESPERA"},
            {"nombre": "Grid CLP / BTC", "win": "0.0%", "estado": "ESPERA"},
            {"nombre": "Momentum SOL", "win": "0.0%", "estado": "ESPERA"},
            {"nombre": "Scalping Cons.", "win": "0.0%", "estado": "ESPERA"},
        ],
    }


def procesar_comando(comando: str) -> None:
    txt = (comando or "").strip()
    if not txt:
        return
    if st.session_state.parada_emergencia:
        st.warning("Parada de emergencia activa. Desactívala en la barra lateral.")
        return
    seg_cool = cooldown_restante()
    if seg_cool > 0:
        mins, segs = divmod(seg_cool, 60)
        st.warning(f"Sistema en Cooldown de protección ({mins:02d}:{segs:02d} restantes). Espera o reinícialo en la barra lateral.")
        return

    ahora_str = hora_buin().strftime("%H:%M:%S")
    upper = txt.upper()
    red = "SOLANA" if ("SOL" in upper or "SWAP" in upper or "JUPITER" in upper) else "BUDA"
    accion = "SWAP" if "SWAP" in upper else ("VENTA" if "VENT" in upper or "SELL" in upper else "COMPRA")
    par = "SOL/USDC" if red == "SOLANA" else "BTC/CLP"

    st.session_state.logs_reales.insert(
        0,
        {
            "Hora": ahora_str,
            "Red": red,
            "Acción": accion,
            "Par": par,
            "Monto CLP": "$0",
            "Cantidad": "0",
            "Estado": "REGISTRADA",
        },
    )


def render_sidebar(precios: dict, datos: dict, seg_cool: int) -> None:
    with st.sidebar:
        st.markdown("### ⚡ T.R.A.D.I.N.G. EJECUCIÓN")
        st.caption("NODO BUIN · MODO SEGURO")
        st.divider()

        st.markdown("#### 🔌 CONEXIÓN")
        b_cls = "badge-ok" if precios["buda_ok"] else "badge-warn"
        s_cls = "badge-ok" if precios["solana_ok"] else "badge-warn"
        st.markdown(
            f'<span class="badge-ok">ONLINE</span>'
            f'<span class="{b_cls}">BUDA: {"OK" if precios["buda_ok"] else "OFF"}</span>'
            f'<span class="{s_cls}">SOLANA: {"OK" if precios["solana_ok"] else "OFF"}</span>',
            unsafe_allow_html=True,
        )
        modo_txt = "Modo Demo Visual" if st.session_state.modo_demo else "Cuenta en $0"
        st.caption(f"Latencia: {precios['latencia_ms']}ms · {modo_txt}")
        st.divider()

        st.markdown("#### ⚙️ PARÁMETROS DE EJECUCIÓN")
        st.session_state.modo_demo = st.toggle("👁️ Vista Demo Visual", value=st.session_state.modo_demo)

        bloqueado = st.session_state.parada_emergencia or seg_cool > 0
        if bloqueado:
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
            st.session_state.max_riesgo = st.number_input("Max Riesgo (%)", min_value=0.0, max_value=25.0, value=float(st.session_state.max_riesgo), step=0.1)
        with c_r2:
            st.session_state.stop_loss = st.number_input("Stop Loss (%)", min_value=0.0, max_value=25.0, value=float(st.session_state.stop_loss), step=0.1)
        st.divider()

        st.markdown("#### 🛡️ PROTECCIÓN COOLDOWN")
        st.caption(f"Racha pérdidas: {st.session_state.perdidas_seguidas} / {MAX_PERDIDAS_SEGUIDAS} · Pausa: {COOLDOWN_MINUTOS} min")
        if seg_cool > 0:
            mins, segs = divmod(seg_cool, 60)
            st.warning(f"ENFRIAMIENTO: {mins:02d}:{segs:02d}")
            if st.button("🔄 Reiniciar Cooldown", use_container_width=True):
                st.session_state.cooldown_hasta = None
                st.session_state.perdidas_seguidas = 0
                st.rerun()
        elif st.session_state.modo_demo:
            c_t1, c_t2 = st.columns(2)
            with c_t1:
                if st.button("Sim. Pérdida", use_container_width=True):
                    registrar_resultado_racha(True)
                    st.rerun()
            with c_t2:
                if st.button("Sim. Ganancia", use_container_width=True):
                    registrar_resultado_racha(False)
                    st.rerun()
        st.divider()

        st.markdown("#### 💼 SALDOS EN CARTERA")
        sol_usd_total = datos["saldo_sol"] * precios["sol_usd"]
        st.markdown(
            f'<div class="card-panel">'
            f'<div style="font-size:0.9rem;font-weight:700;color:#34d399;">${datos["saldo_buda_clp"]:,.0f} CLP</div>'
            f'<div style="font-size:0.74rem;color:#94a3b8;">Buda.com</div>'
            f'<div style="font-size:0.86rem;font-weight:700;color:#c4b5fd;margin-top:6px;">{datos["saldo_sol"]:.2f} SOL</div>'
            f'<div style="font-size:0.74rem;color:#94a3b8;">${sol_usd_total:,.0f} USD · Solana</div>'
            f'</div>',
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
                st.rerun()


def main() -> None:
    try:
        inicializar_estado()
        aplicar_estilo()

        if not st.session_state.acceso_ok:
            render_acceso()
            return

        precios = obtener_precios_mercado()
        seg_cool = cooldown_restante()
        datos = obtener_datos_vista(precios)
        render_sidebar(precios, datos, seg_cool)

        bot_ok = st.session_state.bot_activo and not st.session_state.parada_emergencia and seg_cool == 0
        if st.session_state.parada_emergencia:
            estado_bot, bot_badge_cls = "PARADA", "badge-err"
        elif seg_cool > 0:
            estado_bot, bot_badge_cls = "COOLDOWN", "badge-cool"
        elif bot_ok:
            estado_bot, bot_badge_cls = "ACTIVO", "badge-ok"
        else:
            estado_bot, bot_badge_cls = "DETENIDO", "badge-warn"

        demo_badge = '<span class="badge-warn" style="margin-left:6px;vertical-align:middle;">DEMO VISUAL</span>' if st.session_state.modo_demo else ""

        st.markdown(
            f'<div class="banner-box">'
            f'<div style="font-size:1.18rem;font-weight:800;color:#f8fafc;">'
            f'<span style="color:#38bdf8;">⚡</span> T.R.A.D.I.N.G. AUTOMÁTICO — NODO BUIN'
            f'<span class="{bot_badge_cls}" style="margin-left:8px;vertical-align:middle;">BOT {estado_bot}</span>'
            f'{demo_badge}'
            f'</div>'
            f'<div style="font-size:0.78rem;color:#cbd5e1;margin-top:4px;">'
            f'Ejecución Algorítmica Independiente · Buda.com (CLP) · Solana DeFi (Phantom / Jupiter) · Control de Racha'
            f'</div></div>',
            unsafe_allow_html=True,
        )

        if seg_cool > 0:
            mins, segs = divmod(seg_cool, 60)
            st.markdown(
                f'<div class="cooldown-box">'
                f'<b>🛡️ COOLDOWN ACTIVO ({mins:02d}:{segs:02d}):</b> Se detectaron {MAX_PERDIDAS_SEGUIDAS} pérdidas consecutivas. '
                f'La rama de ejecución queda en pausa preventiva durante {COOLDOWN_MINUTOS} minutos.'
                f'</div>',
                unsafe_allow_html=True,
            )

        ben_cls = "kpi-val-pos" if datos["beneficio_24h"] > 0 else ("kpi-val-neg" if datos["beneficio_24h"] < 0 else "kpi-val")
        ben_sign = "+" if datos["beneficio_24h"] > 0 else ""
        cool_txt = f"{seg_cool // 60:02d}:{seg_cool % 60:02d}" if seg_cool > 0 else "LISTO"

        m1, m2, m3, m4, m5 = st.columns(5)
        with m1:
            st.markdown(
                f'<div class="kpi-card"><div class="kpi-title">Capital Total</div>'
                f'<div class="kpi-val">${datos["capital_clp"]:,.0f}</div>'
                f'<div class="kpi-sub">CLP Consolidado</div></div>',
                unsafe_allow_html=True,
            )
        with m2:
            st.markdown(
                f'<div class="kpi-card"><div class="kpi-title">Beneficio 24h</div>'
                f'<div class="{ben_cls}">{ben_sign}${datos["beneficio_24h"]:,.0f}</div>'
                f'<div class="kpi-sub" style="color:{"#34d399" if datos["pct_24h"] > 0 else "#94a3b8"};">{ben_sign}{datos["pct_24h"]:.2f}% hoy</div></div>',
                unsafe_allow_html=True,
            )
        with m3:
            st.markdown(
                f'<div class="kpi-card"><div class="kpi-title">Órdenes (24h)</div>'
                f'<div class="kpi-val" style="color:#38bdf8;">{datos["ordenes_24h"]}</div>'
                f'<div class="kpi-sub">Buda + Solana</div></div>',
                unsafe_allow_html=True,
            )
        with m4:
            st.markdown(
                f'<div class="kpi-card-purple"><div class="kpi-title">Win Rate</div>'
                f'<div class="kpi-val" style="color:#c4b5fd;">{datos["ratio_acierto"]:.1f}%</div>'
                f'<div class="kpi-sub">{"Simulado" if st.session_state.modo_demo else "Sin operaciones"}</div></div>',
                unsafe_allow_html=True,
            )
        with m5:
            card_c = "kpi-card-red" if seg_cool > 0 else "kpi-card-purple"
            st.markdown(
                f'<div class="{card_c}"><div class="kpi-title">Cooldown</div>'
                f'<div class="kpi-val" style="color:{"#f87171" if seg_cool > 0 else "#a78bfa"};">{cool_txt}</div>'
                f'<div class="kpi-sub">Racha: {st.session_state.perdidas_seguidas}/{MAX_PERDIDAS_SEGUIDAS}</div></div>',
                unsafe_allow_html=True,
            )

        col_izq, col_der = st.columns([1.85, 1.05])

        with col_izq:
            st.markdown('<div class="card-panel">', unsafe_allow_html=True)
            st.markdown("#### 📈 GRÁFICO EN TIEMPO REAL · CARTERA CLP & SOL/USD")
            st.line_chart(datos["serie"]["Cartera CLP"], height=250)
            btc_txt = f"${precios['btc_clp']:,.0f} CLP" if precios["btc_clp"] > 0 else "$0 CLP"
            sol_txt = f"${precios['sol_usd']:,.2f} USD" if precios["sol_usd"] > 0 else "$0.00 USD"
            st.caption(f"BTC/CLP (Buda): {btc_txt} · SOL/USD: {sol_txt} · Estrategia: {st.session_state.estrategia}")
            st.markdown("</div>", unsafe_allow_html=True)

            st.markdown('<div class="card-panel">', unsafe_allow_html=True)
            st.markdown("#### 🌿 RAMAS DE ESTRATEGIA (AGENTES)")
            for rama in datos["ramas"]:
                b_cls = "badge-ok" if rama["estado"] == "ACTIVA" else "badge-warn"
                if seg_cool > 0 and rama["estado"] == "ACTIVA":
                    b_cls, est_txt = "badge-cool", "COOLDOWN"
                else:
                    est_txt = rama["estado"]
                st.markdown(
                    f'<div class="branch-row">'
                    f'<span><b>{rama["nombre"]}</b></span>'
                    f'<span style="color:#c4b5fd;font-weight:700;">WR {rama["win"]}</span>'
                    f'<span class="{b_cls}">{est_txt}</span>'
                    f'</div>',
                    unsafe_allow_html=True,
                )
            st.markdown("</div>", unsafe_allow_html=True)

        with col_der:
            st.markdown('<div class="card-panel">', unsafe_allow_html=True)
            st.markdown("#### ⚡ EJECUCIÓN Y ÓRDENES EN VIVO")
            st.markdown(
                f'<div class="exec-buda"><div style="font-size:0.74rem;color:#34d399;font-weight:700;">Última Operación Buda</div>'
                f'<div style="font-size:0.86rem;color:#f8fafc;font-weight:700;">{datos["buda_linea"]}</div>'
                f'<div style="font-size:0.7rem;color:#a7f3d0;">{datos["buda_sub"]}</div></div>'
                f'<div class="exec-sol"><div style="font-size:0.74rem;color:#c4b5fd;font-weight:700;">Swap Solana (Jupiter)</div>'
                f'<div style="font-size:0.86rem;color:#f8fafc;font-weight:700;">{datos["sol_linea"]}</div>'
                f'<div style="font-size:0.7rem;color:#ddd6fe;">{datos["sol_sub"]}</div></div>',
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
                            "Vol": datos["vol_ob"],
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
                            "Vol": datos["vol_ob"],
                        }
                    ),
                    hide_index=True,
                    use_container_width=True,
                    height=135,
                )
            st.markdown("</div>", unsafe_allow_html=True)

        st.markdown('<div class="card-panel">', unsafe_allow_html=True)
        st.markdown("#### 📋 REGISTRO DE OPERACIONES EN VIVO (LOGS)")
        if datos["logs"]:
            st.dataframe(pd.DataFrame(datos["logs"]), hide_index=True, use_container_width=True, height=180)
        else:
            st.caption("Sin operaciones registradas todavía.")
        st.markdown("</div>", unsafe_allow_html=True)

        orden_cmd = st.chat_input('Consola de comandos trading: "Escribe orden de mercado..." (ej: compra btc, swap sol)')
        if orden_cmd:
            procesar_comando(orden_cmd)
            st.rerun()

    except Exception as exc:
        st.exception(exc)


if __name__ == "__main__":
    main()
