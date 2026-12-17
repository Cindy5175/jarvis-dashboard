from datetime import datetime
import os
import random
from zoneinfo import ZoneInfo
import requests
import streamlit as st
import pandas as pd
import plotly.graph_objects as go

st.set_page_config(
    page_title="U.L.T.R.O.N IA — Nodo Buin",
    page_icon="🔴",
    layout="wide",
    initial_sidebar_state="expanded"
)

TZ_BUIN = ZoneInfo("America/Santiago")
CLAVE_DEFECTO = "lajefa"

# Estilo general Cyber Rojo
CSS_ESTILOS = """
<style>
    body { background-color: #0f1115; }
    .stApp { background-color: #0f1115; color: #f8fafc; }
    div[data-testid="stSidebar"] {
        background-color: #14171d !important;
        border-right: 1px solid #ef4444 !important;
    }
    div[data-testid="metric-container"] {
        background-color: #191d24;
        border: 1px solid #2d333f;
        padding: 12px;
        border-radius: 8px;
        border-left: 3px solid #ef4444;
    }
    .status-badge {
        display: inline-block;
        padding: 4px 8px;
        border-radius: 4px;
        font-weight: bold;
        font-size: 0.75rem;
    }
    .badge-green { background-color: rgba(16, 185, 129, 0.15); color: #10b981; border: 1px solid #10b981; }
    .stButton>button {
        border: 1px solid #ef4444 !important;
        background-color: #7f1d1d !important;
        color: #f8fafc !important;
    }
    .stButton>button:hover {
        background-color: #dc2626 !important;
        border-color: #f87171 !important;
    }
</style>
"""
st.markdown(CSS_ESTILOS, unsafe_allow_html=True)

# Inicializar estados
if "acceso_ok" not in st.session_state:
    st.session_state.acceso_ok = False
if "mensajes" not in st.session_state:
    st.session_state.mensajes = [{"rol": "assistant", "texto": "🔴 U.L.T.R.O.N. activo en Nodo Buin. Listo para tus instrucciones, jefa."}]
if "notas" not in st.session_state:
    st.session_state.notas = []
if "bot_activo" not in st.session_state:
    st.session_state.bot_activo = True
if "operaciones" not in st.session_state:
    st.session_state.operaciones = [
        {"hora": "23:04:12", "origen": "BUDA", "tipo": "COMPRA", "par": "BTC/CLP", "monto": "$85,240,000", "cantidad": "0.005 BTC", "estado": "COMPLETADA"},
        {"hora": "23:01:45", "origen": "SOLANA", "tipo": "SWAP", "par": "SOL ⇄ USDC", "monto": "Jupiter API", "cantidad": "1.20 SOL", "estado": "COMPLETADA"},
        {"hora": "22:48:30", "origen": "BUDA", "tipo": "VENTA", "par": "ETH/CLP", "monto": "$2,980,000", "cantidad": "0.15 ETH", "estado": "COMPLETADA"},
    ]

# Funciones de utilidad
def obtener_secreto(nombre: str, defecto: str = "") -> str:
    try:
        if nombre in st.secrets:
            return str(st.secrets[nombre]).strip()
    except Exception:
        pass
    return str(os.getenv(nombre, defecto)).strip()

def generar_grafico():
    fechas = pd.date_range(end=datetime.now(), periods=30, freq="15min")
    opens = [85200000 + random.randint(-300000, 300000) for _ in range(30)]
    closes = [o + random.randint(-400000, 400000) for o in opens]
    highs = [max(o, c) + random.randint(50000, 150000) for o, c in zip(opens, closes)]
    lows = [min(o, c) - random.randint(50000, 150000) for o, c in zip(opens, closes)]
    fig = go.Figure(data=[go.Candlestick(x=fechas, open=opens, high=highs, low=lows, close=closes,
                                        increasing_line_color='#10b981', decreasing_line_color='#ef4444')])
    fig.update_layout(template="plotly_dark", margin=dict(l=10, r=10, t=10, b=10), height=300,
                      paper_bgcolor="#14171d", plot_bgcolor="#14171d", xaxis_rangeslider_visible=False)
    return fig

# Control de acceso
clave_esperada = obtener_secreto("ACCESO_CLAVE") or CLAVE_DEFECTO
if not st.session_state.acceso_ok:
    c1, c2, c3 = st.columns([1, 1.5, 1])
    with c2:
        st.markdown("<div style='border:1px solid #ef4444; background:#14171d; border-radius:10px; padding:25px; margin-top:50px;'><h2 style='color:#ef4444; text-align:center;'>🔐 U.L.T.R.O.N. — Nodo Buin</h2></div>", unsafe_allow_html=True)
        with st.form("f_acceso", clear_on_submit=True):
            pwd = st.text_input("Clave de Acceso (Jefa)", type="password")
            if st.form_submit_button("Activar Enlace", use_container_width=True):
                if pwd == clave_esperada:
                    st.session_state.acceso_ok = True
                    st.rerun()
                else:
                    st.error("Clave incorrecta.")
    st.stop()

# BARRA LATERAL
with st.sidebar:
    st.markdown("<h2 style='color:#ef4444; margin-bottom:0;'>🔴 ULTRÓN TRADING</h2>", unsafe_allow_html=True)
    st.markdown("<span class='status-badge badge-green'>⚡ ENLACE VIVO • NODO BUIN</span>", unsafe_allow_html=True)
    st.markdown("---")
    
    # Selector de Pantalla
    pantalla = st.radio("SELECCIÓN DE NÚCLEO", ["💬 Centro de Control (Chat)", "📈 Terminal de Trading"], index=1)
    
    st.markdown("---")
    st.markdown("#### ⚙️ ESTADO DE RED")
    st.markdown("<span class='status-badge badge-green'>BUDA API: CONECTADO</span>", unsafe_allow_html=True)
    st.markdown("<span class='status-badge badge-green'>SOLANA RPC: ACTIVO</span>", unsafe_allow_html=True)
    st.markdown("---")
    
    st.markdown("#### 📊 SALDOS TOTALES")
    st.markdown("<small>Buda (CLP)</small><br><strong>$4,850,200 CLP</strong>", unsafe_allow_html=True)
    st.markdown("<small>Solana (Phantom)</small><br><strong>18.42 SOL ($3,120 USD)</strong>", unsafe_allow_html=True)
    st.markdown("---")
    st.caption("⚠️ Acceso Administrador · Jefa")

# CABECERA GENERAL
ahora = datetime.now(TZ_BUIN).strftime("%d-%m-%Y · %H:%M:%S")
st.markdown(f"<div style='border:1px solid #ef4444; background:#7f1d1d; border-radius:10px; padding:12px; margin-bottom:15px;'><h3 style='margin:0; color:#fff;'>🔴 U.L.T.R.O.N. IA — {pantalla}</h3><small style='color:#f87171;'>BUIN · {ahora} · Buda.com (CLP) ⇄ Solana (Phantom)</small></div>", unsafe_allow_html=True)

# PANTALLA 1: CHAT
if pantalla == "💬 Centro de Control (Chat)":
    col_c, col_n = st.columns([2.2, 1])
    with col_c:
        for m in st.session_state.mensajes:
            with st.chat_message("assistant" if m["rol"] == "assistant" else "user"):
                st.write(m["texto"])
        orden = st.chat_input("Escribe tu orden para Ultrón...")
        if orden:
            st.session_state.mensajes.append({"rol": "user", "texto": orden})
            st.session_state.mensajes.append({"rol": "assistant", "texto": f"Entendido, jefa. Procesando en el Nodo Buin: '{orden}'."})
            st.rerun()
    with col_n:
        st.markdown("#### 📝 Notas Rápidas")
        with st.form("f_nota", clear_on_submit=True):
            n = st.text_input("Agregar nota")
            if st.form_submit_button("Guardar") and n.strip():
                st.session_state.notas.append(n.strip())
        for nt in st.session_state.notas:
            st.write(f"• {nt}")

# PANTALLA 2: TRADING AUTOMÁTICO (IDÉNTICO A LA IMAGEN)
else:
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Capital Total", "$7,970,200 CLP", delta="+1.82% hoy")
    m2.metric("Beneficio 24h", "+$142,500 CLP", delta="+$24,100")
    m3.metric("Órdenes Ejecutadas (24h)", "47", delta="100% éxito")
    m4.metric("Ratio de Acierto", "68.1%", delta="+2.3%")

    col_g, col_e = st.columns([2.2, 1.2])
    with col_g:
        st.markdown("<h5 style='color:#f87171;'>📈 BTC/CLP (Buda) / SOL/USDC</h5>", unsafe_allow_html=True)
        st.plotly_chart(generar_grafico(), use_container_width=True)
    with col_e:
        st.markdown("<h5 style='color:#f87171;'>📊 EJECUCIÓN EN TIEMPO REAL</h5>", unsafe_allow_html=True)
        st.markdown("<div style='background:#14171d; border:1px solid #10b981; border-radius:6px; padding:10px; margin-bottom:10px;'><strong>COMPRA 0.005 BTC @ Buda.com</strong><br><small>$85,240,000 CLP/BTC | Completada</small></div>", unsafe_allow_html=True)
        st.markdown("<div style='background:#14171d; border:1px solid #a855f7; border-radius:6px; padding:10px;'><strong>1.20 SOL ⇄ USDC (Jupiter API)</strong><br><small>TX: 4m ago | Completada</small></div>", unsafe_allow_html=True)

    col_t, col_cmd = st.columns([2.2, 1.2])
    with col_t:
        st.markdown("<h5 style='color:#f87171;'>📝 REGISTRO DE OPERACIONES EN VIVO</h5>", unsafe_allow_html=True)
        st.dataframe(pd.DataFrame(st.session_state.operaciones), hide_index=True, use_container_width=True)
    with col_cmd:
        st.markdown("<h5 style='color:#f87171;'>💬 COMANDOS ULTRÓN TRADING</h5>", unsafe_allow_html=True)
        cmd_t = st.text_input("Escribe comando para el bot...", placeholder="Ej: 'Pausa operaciones' o 'Reporte'")
        if cmd_t:
            st.toast(f"Comando recibido: {cmd_t}")
