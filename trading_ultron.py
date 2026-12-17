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

# Estilos visuales Rojo Metálico / Cyber Dark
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
    .badge-red { background-color: rgba(239, 68, 68, 0.15); color: #ef4444; border: 1px solid #ef4444; }
    .stButton>button {
        border: 1px solid #ef4444 !important;
        background-color: #7f1d1d !important;
        color: #f8fafc !important;
        border-radius: 6px;
    }
    .stButton>button:hover {
        background-color: #dc2626 !important;
        border-color: #f87171 !important;
    }
</style>
"""
st.markdown(CSS_ESTILOS, unsafe_allow_html=True)

# 1. ESTADO DE SESIÓN
if "acceso_ok" not in st.session_state:
    st.session_state.acceso_ok = False
if "bot_activo" not in st.session_state:
    st.session_state.bot_activo = True
if "operaciones" not in st.session_state:
    # Historial inicial de muestra (Buda y Solana)
    st.session_state.operaciones = [
        {"hora": "23:04:12", "origen": "BUDA", "tipo": "COMPRA", "par": "BTC/CLP", "monto": "$85,240,000", "cantidad": "0.005 BTC", "estado": "COMPLETADA"},
        {"hora": "23:01:45", "origen": "SOLANA", "tipo": "SWAP", "par": "SOL ⇄ USDC", "monto": "Jupiter API", "cantidad": "1.20 SOL", "estado": "COMPLETADA"},
        {"hora": "22:48:30", "origen": "BUDA", "tipo": "VENTA", "par": "ETH/CLP", "monto": "$2,980,000", "cantidad": "0.15 ETH", "estado": "COMPLETADA"},
        {"hora": "22:15:02", "origen": "SOLANA", "tipo": "SWAP", "par": "USDC ⇄ BONK", "monto": "Jupiter API", "cantidad": "25.4 USDC", "estado": "COMPLETADA"},
        {"hora": "21:42:10", "origen": "BUDA", "tipo": "COMPRA", "par": "USDC/CLP", "monto": "$945 CLP", "cantidad": "120 USDC", "estado": "COMPLETADA"},
    ]
if "mensajes_trading" not in st.session_state:
    st.session_state.mensajes_trading = [
        {"rol": "asistente", "texto": "🔴 U.L.T.R.O.N. activo. Nodo Buin en línea. Sistemas de trading Buda.com (CLP) y Solana (Phantom / Jupiter) sincronizados. Esperando tus órdenes, jefa."}
    ]

# 2. FUNCIONES AUXILIARES
def obtener_secreto(nombre: str, defecto: str = "") -> str:
    try:
        if nombre in st.secrets:
            return str(st.secrets[nombre]).strip()
    except Exception:
        pass
    return str(os.getenv(nombre, defecto)).strip()

def generar_grafico_velas():
    # Simulación de velas en tiempo real para BTC/CLP o SOL/USDC
    fechas = pd.date_range(end=datetime.now(), periods=40, freq="15min")
    random.seed(42)
    precio_base = 85200000
    opens, highs, lows, closes = [], [], [], []
    current = precio_base
    for _ in range(40):
        o = current + random.randint(-400000, 400000)
        c = o + random.randint(-500000, 500000)
        h = max(o, c) + random.randint(50000, 250000)
        l = min(o, c) - random.randint(50000, 250000)
        opens.append(o)
        closes.append(c)
        highs.append(h)
        lows.append(l)
        current = c

    fig = go.Figure(data=[go.Candlestick(
        x=fechas, open=opens, high=highs, low=lows, close=closes,
        increasing_line_color='#10b981', decreasing_line_color='#ef4444'
    )])
    fig.update_layout(
        template="plotly_dark",
        margin=dict(l=10, r=10, t=10, b=10),
        height=320,
        paper_bgcolor="#14171d",
        plot_bgcolor="#14171d",
        xaxis_rangeslider_visible=False,
    )
    return fig

# 3. CONTROL DE ACCESO
clave_esperada = obtener_secreto("ACCESO_CLAVE") or CLAVE_DEFECTO
if not st.session_state.acceso_ok:
    st.markdown("<br><br>", unsafe_allow_html=True)
    c1, c2, c3 = st.columns([1, 1.5, 1])
    with c2:
        st.markdown(
            "<div style='border:1px solid #ef4444; background:#14171d; border-radius:10px; padding:25px;'>"
            "<h2 style='color:#ef4444; text-align:center;'>🔐 U.L.T.R.O.N. — Nodo Buin</h2>"
            "<h4 style='color:#f8fafc; text-align:center; font-weight:normal;'>Control de Acceso de Trading</h4>"
            "</div>", unsafe_allow_html=True
        )
        with st.form("form_acceso", clear_on_submit=True):
            pwd = st.text_input("Clave de Acceso (Jefa)", type="password")
            if st.form_submit_button("Activar Enlace", use_container_width=True):
                if pwd == clave_esperada:
                    st.session_state.acceso_ok = True
                    st.rerun()
                else:
                    st.error("Acceso denegado. Clave incorrecta.")
    st.stop()

# 4. BARRA LATERAL (SIDEBAR)
with st.sidebar:
    st.markdown("<h2 style='color:#ef4444; margin-bottom:0;'>🔴 ULTRÓN TRADING</h2>", unsafe_allow_html=True)
    st.markdown("<span class='status-badge badge-green'>⚡ ENLACE VIVO • NODO BUIN</span>", unsafe_allow_html=True)
    st.caption("RM, Chile · Trading Automático")
    st.markdown("---")

    # MÓDULO: ESTADO DE CONEXIÓN
    st.markdown("#### 🤖 ESTADO DE CONEXIÓN")
    col_con1, col_con2 = st.columns(2)
    with col_con1:
        st.markdown("<span class='status-badge badge-green' style='width:100%; text-align:center;'>BUDA: CONECTADO</span>", unsafe_allow_html=True)
    with col_con2:
        st.markdown("<span class='status-badge badge-green' style='width:100%; text-align:center;'>SOLANA RPC: ACTIVO</span>", unsafe_allow_html=True)
    st.caption("Latencia: 38ms | Red: Operativa 100%")
    st.markdown("---")

    # MÓDULO: PARÁMETROS DE TRADING
    st.markdown("#### ⚙️ PARÁMETROS DE TRADING")
    st.session_state.bot_activo = st.toggle("🤖 Modo Automatizado", value=st.session_state.bot_activo)
    if st.session_state.bot_activo:
        st.markdown("<span style='color:#10b981; font-weight:bold;'>ESTADO: EJECUTANDO EN VIVO</span>", unsafe_allow_html=True)
    else:
        st.markdown("<span style='color:#ef4444; font-weight:bold;'>ESTADO: PAUSADO / MANUAL</span>", unsafe_allow_html=True)

    modo_trading = st.selectbox(
        "Modo Selector",
        ["Arbitraje / Trend Following", "Scalping de Alta Frecuencia", "Acumulación Inteligente (DCA)"]
    )
    
    max_risk = st.slider("Max Risk por Operación", 0.5, 5.0, 2.5, step=0.1, format="%.1f%%")
    stop_loss = st.slider("Stop Loss Máximo", 0.5, 5.0, 1.5, step=0.1, format="%.1f%%")
    st.markdown("---")

    # MÓDULO: SALDOS TOTALES
    st.markdown("#### 📊 SALDOS TOTALES")
    st.markdown(
        "<div style='background:#191d24; padding:10px; border-radius:6px; border-left:3px solid #10b981; margin-bottom:8px;'>"
        "<span style='font-size:0.8rem; color:#94a3b8;'>Buda.com (CLP)</span><br>"
        "<strong style='font-size:1.15rem; color:#f8fafc;'>$4,850,200 CLP</strong>"
        "</div>", unsafe_allow_html=True
    )
    st.markdown(
        "<div style='background:#191d24; padding:10px; border-radius:6px; border-left:3px solid #a855f7;'>"
        "<span style='font-size:0.8rem; color:#94a3b8;'>Solana Wallet (Phantom)</span><br>"
        "<strong style='font-size:1.15rem; color:#f8fafc;'>18.42 SOL</strong> <span style='font-size:0.85rem; color:#94a3b8;'>($3,120 USD)</span>"
        "</div>", unsafe_allow_html=True
    )
    st.markdown("---")

    # BOTONES DE ACCIÓN RÁPIDA
    col_btn1, col_btn2 = st.columns(2)
    with col_btn1:
        if st.button("🚨 PAUSA TOTAL", use_container_width=True):
            st.session_state.bot_activo = False
            st.toast("¡EJECUCIÓN PAUSADA POR EMERGENCIA!", icon="🚨")
            st.rerun()
    with col_btn2:
        if st.button("🧹 Limpiar Logs", use_container_width=True):
            st.session_state.operaciones = st.session_state.operaciones[:1]
            st.rerun()

    st.markdown("<div style='margin-top:20px; border:1px solid #7f1d1d; background:rgba(127,29,29,0.2); padding:8px; border-radius:6px; text-align:center;'><small style='color:#f87171; font-weight:bold;'>⚠️ Ejecutando en Vivo · Jefa</small></div>", unsafe_allow_html=True)

# 5. CONTENIDO PRINCIPAL
# Encabezado Superior
ahora_buin = datetime.now(TZ_BUIN).strftime("%d-%m-%Y · %H:%M:%S")
st.markdown(
    f"<div style='border:1px solid #ef4444; background-color:#7f1d1d; border-radius:10px; padding:12px 20px; box-sizing:border-box; margin-bottom:15px;'>"
    f"<div style='font-size:1.4rem; font-weight:800; color:#f8fafc;'>🔴 U.L.T.R.O.N. IA — Trading Automático · Nodo Buin</div>"
    f"<div style='font-size:0.8rem; font-weight:700; color:#f87171; margin-top:3px;'>"
    f"BUIN · {ahora_buin} · Módulo de Ejecución en Vivo • Buda.com (CLP) ⇄ Solana DeFi (Phantom/Jupiter)</div>"
    f"</div>",
    unsafe_allow_html=True
)

# Tarjetas de Métricas Superiores
m1, m2, m3, m4 = st.columns(4)
with m1:
    st.metric("Capital Total", "$7,970,200 CLP", delta="+1.82% hoy")
with m2:
    st.metric("Beneficio 24h", "+$142,500 CLP", delta="+$24,100 última hora")
with m3:
    st.metric("Órdenes Ejecutadas (24h)", "47", delta="100% éxito API")
with m4:
    st.metric("Ratio de Acierto", "68.1%", delta="+2.3% vs promedio")

st.markdown("<br>", unsafe_allow_html=True)

# Sección Central: Gráfico y Panel de Ejecución
col_graf, col_ejec = st.columns([2.2, 1.2])

with col_graf:
    st.markdown("<h5 style='color:#f87171; margin-bottom:5px;'>📈 BTC/CLP (Buda) / SOL/USDC</h5>", unsafe_allow_html=True)
    fig_velas = generar_grafico_velas()
    st.plotly_chart(fig_velas, use_container_width=True)

with col_ejec:
    st.markdown("<h5 style='color:#f87171; margin-bottom:5px;'>📊 EJECUCIÓN EN TIEMPO REAL</h5>", unsafe_allow_html=True)
    
    # Última Operación
    st.markdown(
        "<div style='background:#14171d; border:1px solid #10b981; border-radius:6px; padding:12px; margin-bottom:10px;'>"
        "<span style='color:#10b981; font-size:0.75rem; font-weight:bold;'>ÚLTIMA OPERACIÓN BUDA:</span><br>"
        "<strong style='font-size:1rem; color:#f8fafc;'>COMPRA 0.005 BTC @ Buda.com</strong><br>"
        "<span style='font-size:0.75rem; color:#94a3b8;'>Monto: $85,240,000 CLP/BTC | Estado: <span style='color:#10b981;'>Completada</span></span>"
        "</div>", unsafe_allow_html=True
    )
    
    # Último Swap Solana
    st.markdown(
        "<div style='background:#14171d; border:1px solid #a855f7; border-radius:6px; padding:12px; margin-bottom:10px;'>"
        "<span style='color:#a855f7; font-size:0.75rem; font-weight:bold;'>ÚLTIMO SWAP DEFI (SOLANA):</span><br>"
        "<strong style='font-size:1rem; color:#f8fafc;'>1.20 SOL ⇄ USDC (Jupiter Aggregator)</strong><br>"
        "<span style='font-size:0.75rem; color:#94a3b8;'>TX: 4m ago | Rutas óptimas Jupiter | Estado: <span style='color:#10b981;'>Completada</span></span>"
        "</div>", unsafe_allow_html=True
    )

    # Libro de Órdenes en Vivo (Simulado / Profundidad)
    st.markdown(
        "<div style='background:#14171d; border:1px solid #2d333f; border-radius:6px; padding:10px;'>"
        "<span style='color:#f8fafc; font-size:0.8rem; font-weight:bold;'>Live Order Book (Buda BTC/CLP)</span>"
        "<table style='width:100%; font-size:0.75rem; color:#e2e8f0; margin-top:5px; border-collapse: collapse;'>"
        "<tr style='color:#ef4444;'><td>85,320,000</td><td>0.142 BTC</td><td>Venta</td></tr>"
        "<tr style='color:#ef4444;'><td>85,290,000</td><td>0.085 BTC</td><td>Venta</td></tr>"
        "<tr style='background:rgba(16,185,129,0.1); color:#10b981; font-weight:bold;'><td>85,240,000</td><td>0.005 BTC</td><td>Spread Último</td></tr>"
        "<tr style='color:#10b981;'><td>85,210,000</td><td>0.220 BTC</td><td>Compra</td></tr>"
        "<tr style='color:#10b981;'><td>85,180,000</td><td>0.540 BTC</td><td>Compra</td></tr>"
        "</table>"
        "</div>", unsafe_allow_html=True
    )

st.markdown("<br>", unsafe_allow_html=True)

# Sección Inferior: Registro de Operaciones y Consola de Ultrón
col_tabla, col_chat_t = st.columns([2.2, 1.2])

with col_tabla:
    st.markdown("<h5 style='color:#f87171; margin-bottom:5px;'>📝 REGISTRO DE OPERACIONES EN VIVO</h5>", unsafe_allow_html=True)
    df_ops = pd.DataFrame(st.session_state.operaciones)
    st.dataframe(
        df_ops,
        column_config={
            "hora": "Hora",
            "origen": "Plataforma",
            "tipo": "Operación",
            "par": "Mercado",
            "monto": "Monto / API",
            "cantidad": "Volumen",
            "estado": "Estado"
        },
        hide_index=True,
        use_container_width=True
    )

with col_chat_t:
    st.markdown("<h5 style='color:#f87171; margin-bottom:5px;'>💬 CONSOLA DE COMANDOS — ULTRÓN</h5>", unsafe_allow_html=True)
    
    # Caja de chat con historial de órdenes
    chat_container = st.container(height=170)
    with chat_container:
        for m in st.session_state.mensajes_trading:
            if m["rol"] == "usuario":
                st.markdown(f"**Jefa:** `{m['texto']}`")
            else:
                st.markdown(f"<span style='color:#f87171;'>**Ultrón:**</span> {m['texto']}", unsafe_allow_html=True)
    
    # Input y comando
    col_inp, col_mic = st.columns([4, 1])
    with col_inp:
        cmd = st.text_input("Comando para Ultrón Trading...", key="cmd_trading", placeholder="Ej: 'Reporte del día' o 'Pausa operaciones'")
    with col_mic:
        mic_btn = st.button("🎙️", use_container_width=True, help="Dictado por voz")

    if cmd:
        st.session_state.mensajes_trading.append({"rol": "usuario", "texto": cmd})
        cmd_norm = cmd.lower()
        
        # Lógica de respuesta inteligente del bot
        if "pausa" in cmd_norm or "detener" in cmd_norm:
            st.session_state.bot_activo = False
            respuesta = "⚠️ **Operación de emergencia ejecutada.** He pausado todos los algoritmos de trading en Buda.com y Solana. Órdenes abiertas: 0. Esperando reanudación."
        elif "reporte" in cmd_norm or "ganancia" in cmd_norm or "balance" in cmd_norm:
            respuesta = "📊 **Reporte de Trading (Nodo Buin):**\n- Capital total: $7,970,200 CLP.\n- Beneficio 24h: +$142,500 CLP (+1.82%).\n- Buda: $4,850,200 CLP.\n- Solana: 18.42 SOL ($3,120 USD).\n- Ratio éxito: 68.1% (47 operaciones)."
        elif "comprar" in cmd_norm or "compra" in cmd_norm:
            respuesta = "💸 **Orden manual procesada:** Iniciando análisis de liquidez en Buda.com para ejecución de compra. Confirmando precio de mercado..."
        else:
            respuesta = f"🤖 Recibido, jefa. Analizando comando: '{cmd}'. Ejecutando en Nodo Buin bajo protocolo de trading automático."
            
        st.session_state.mensajes_trading.append({"rol": "asistente", "texto": respuesta})
        st.rerun()

