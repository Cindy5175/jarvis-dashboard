from datetime import datetime
import os
import random
from zoneinfo import ZoneInfo
import requests
import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="U.L.T.R.O.N IA — Nodo Buin",
    page_icon="🔴",
    layout="wide",
    initial_sidebar_state="expanded"
)

TZ_BUIN = ZoneInfo("America/Santiago")
CLAVE_DEFECTO = "lajefa"

# Estilo visual exacto de la interfaz Cyber Dark / Rojo Metálico de la imagen
CSS_ESTILOS = """
<style>
    body { background-color: #0d0f13; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }
    .stApp { background-color: #0d0f13; color: #f8fafc; }
    
    /* Barra lateral */
    div[data-testid="stSidebar"] {
        background-color: #111419 !important;
        border-right: 1px solid #ef4444 !important;
    }
    
    /* Tarjetas de métricas */
    div[data-testid="metric-container"] {
        background-color: #14181f;
        border: 1px solid #232a35;
        border-radius: 8px;
        padding: 14px;
        border-left: 3px solid #ef4444;
    }
    
    /* Cajas y módulos oscuros */
    .modulo-caja {
        background-color: #14181f;
        border: 1px solid #232a35;
        border-radius: 8px;
        padding: 14px;
        margin-bottom: 12px;
    }
    
    .status-badge {
        display: inline-block;
        padding: 4px 8px;
        border-radius: 4px;
        font-weight: bold;
        font-size: 0.72rem;
        text-transform: uppercase;
    }
    .badge-green { background-color: rgba(16, 185, 129, 0.12); color: #10b981; border: 1px solid #10b981; }
    .badge-purple { background-color: rgba(168, 85, 247, 0.12); color: #c084fc; border: 1px solid #a855f7; }
    .badge-red { background-color: rgba(239, 68, 68, 0.12); color: #f87171; border: 1px solid #ef4444; }
    
    /* Botones */
    .stButton>button {
        border: 1px solid #ef4444 !important;
        background-color: #7f1d1d !important;
        color: #f8fafc !important;
        font-weight: 600;
    }
    .stButton>button:hover {
        background-color: #dc2626 !important;
        border-color: #f87171 !important;
    }
    
    /* Tabla del libro de órdenes */
    .order-book-table {
        width: 100%;
        border-collapse: collapse;
        font-size: 0.75rem;
    }
    .order-book-table td {
        padding: 4px 6px;
    }
</style>
"""
st.markdown(CSS_ESTILOS, unsafe_allow_html=True)

# Inicializar estados de sesión
if "acceso_ok" not in st.session_state:
    st.session_state.acceso_ok = False
if "bot_activo" not in st.session_state:
    st.session_state.bot_activo = True
if "mensajes_ultron" not in st.session_state:
    st.session_state.mensajes_ultron = [
        {"rol": "asistente", "texto": "🔴 U.L.T.R.O.N. activo en Nodo Buin. Módulos Buda.com y Solana en línea. Esperando órdenes, jefa."}
    ]
if "operaciones" not in st.session_state:
    st.session_state.operaciones = [
        {"Hora": "23:04:12", "Plataforma": "BUDA", "Acción": "COMPRA", "Mercado": "BTC/CLP", "Precio / API": "$85,240,000 CLP", "Volumen": "0.005 BTC", "Estado": "COMPLETADA"},
        {"Hora": "23:01:45", "Plataforma": "SOLANA", "Acción": "SWAP", "Mercado": "SOL ⇄ USDC", "Precio / API": "Jupiter Aggregator", "Volumen": "1.20 SOL", "Estado": "COMPLETADA"},
        {"Hora": "22:48:30", "Plataforma": "BUDA", "Acción": "VENTA", "Mercado": "ETH/CLP", "Precio / API": "$2,980,000 CLP", "Volumen": "0.15 ETH", "Estado": "COMPLETADA"},
        {"Hora": "22:15:04", "Plataforma": "SOLANA", "Acción": "SWAP", "Mercado": "SOL ⇄ BONK", "Precio / API": "Jupiter Aggregator", "Volumen": "2.50 SOL", "Estado": "COMPLETADA"},
        {"Hora": "21:30:12", "Plataforma": "BUDA", "Acción": "COMPRA", "Mercado": "USDC/CLP", "Precio / API": "$945 CLP", "Volumen": "120 USDC", "Estado": "COMPLETADA"}
    ]

# Funciones auxiliares
def obtener_secreto(nombre: str, defecto: str = "") -> str:
    try:
        if nombre in st.secrets:
            return str(st.secrets[nombre]).strip()
    except Exception:
        pass
    return str(os.getenv(nombre, defecto)).strip()

def generar_datos_grafico():
    fechas = pd.date_range(end=datetime.now(), periods=30, freq="15min")
    random.seed(42)
    # Generamos dos series: precio de BTC en M CLP y una línea de promedio móvil
    base = 85.15
    precios = []
    for _ in range(30):
        base += random.choice([-0.08, -0.04, 0.02, 0.06, 0.11, 0.04, -0.02])
        precios.append(base)
    
    df = pd.DataFrame({
        "Precio BTC (M CLP)": precios,
        "Promedio Móvil (EMA)": pd.Series(precios).rolling(window=5, min_periods=1).mean().tolist()
    }, index=fechas)
    return df

# Control de acceso
clave_esperada = obtener_secreto("ACCESO_CLAVE") or CLAVE_DEFECTO
if not st.session_state.acceso_ok:
    c1, c2, c3 = st.columns([1, 1.5, 1])
    with c2:
        st.markdown("<div style='border:1px solid #ef4444; background:#14181f; border-radius:10px; padding:25px; margin-top:50px;'><h2 style='color:#ef4444; text-align:center;'>🔐 U.L.T.R.O.N. — Nodo Buin</h2><p style='color:#94a3b8; text-align:center;'>Acceso Autorizado · Sistema de Trading</p></div>", unsafe_allow_html=True)
        with st.form("f_acceso", clear_on_submit=True):
            pwd = st.text_input("Clave de Acceso (Jefa)", type="password")
            if st.form_submit_button("Activar Enlace", use_container_width=True):
                if pwd == clave_esperada:
                    st.session_state.acceso_ok = True
                    st.rerun()
                else:
                    st.error("Clave incorrecta.")
    st.stop()

# 1. BARRA LATERAL (SIDEBAR - EXACTO A LA IMAGEN)
with st.sidebar:
    st.markdown("<h3 style='color:#ef4444; margin-bottom:0;'>🔴 ULTRÓN TRADING ONLINE</h3>", unsafe_allow_html=True)
    st.markdown("<span class='status-badge badge-green'>⚡ ENLACE VIVO • BUIN</span>", unsafe_allow_html=True)
    st.markdown("---")

    st.markdown("<h5 style='color:#ef4444; margin-bottom:10px;'>🤖 ESTADO DE CONEXIÓN</h5>", unsafe_allow_html=True)
    st.markdown("<div style='margin-bottom:8px;'><span class='status-badge badge-green' style='width:100%; display:block; text-align:center;'>BUDA API: CONECTADO</span></div>", unsafe_allow_html=True)
    st.markdown("<div style='margin-bottom:8px;'><span class='status-badge badge-green' style='width:100%; display:block; text-align:center;'>SOLANA RPC (PHANTOM): ACTIVO</span></div>", unsafe_allow_html=True)
    st.caption("Latencia: 38ms | Red: Operativa")
    st.markdown("---")

    st.markdown("<h5 style='color:#ef4444; margin-bottom:10px;'>⚙️ PARÁMETROS DE TRADING</h5>", unsafe_allow_html=True)
    st.session_state.bot_activo = st.toggle("🤖 Modo Automatizado: ON", value=st.session_state.bot_activo)
    modo_selector = st.selectbox("Modo Selector", ["Arbitraje / Trend Following", "Scalping de Alta Frecuencia", "DCA Inteligente"])
    
    max_risk = st.slider("Max Risk", 0.5, 5.0, 2.5, format="%.1f%%")
    stop_loss = st.slider("Stop Loss", 0.5, 5.0, 1.8, format="%.1f%%")
    st.markdown("---")

    st.markdown("<h5 style='color:#ef4444; margin-bottom:10px;'>📊 SALDOS TOTALES</h5>", unsafe_allow_html=True)
    st.markdown(
        "<div style='background:#14181f; padding:10px; border-radius:6px; border-left:3px solid #10b981; margin-bottom:8px;'>"
        "<span style='font-size:0.75rem; color:#94a3b8;'>Buda.com (CLP)</span><br>"
        "<strong style='font-size:1.1rem; color:#f8fafc;'>$4,850,200 CLP</strong>"
        "</div>", unsafe_allow_html=True
    )
    st.markdown(
        "<div style='background:#14181f; padding:10px; border-radius:6px; border-left:3px solid #a855f7;'>"
        "<span style='font-size:0.75rem; color:#94a3b8;'>Solana Wallet (Phantom)</span><br>"
        "<strong style='font-size:1.1rem; color:#f8fafc;'>18.42 SOL</strong> <span style='font-size:0.8rem; color:#94a3b8;'>($3,120 USD)</span>"
        "</div>", unsafe_allow_html=True
    )
    st.markdown("---")

    col_b1, col_b2 = st.columns(2)
    with col_b1:
        if st.button("🚨 PAUSA TOTAL", use_container_width=True):
            st.session_state.bot_activo = False
            st.toast("TRADING DETENIDO", icon="🚨")
    with col_b2:
        if st.button("🔄 Refrescar", use_container_width=True):
            st.rerun()

    st.markdown("<br><div style='border:1px solid #7f1d1d; background:rgba(127,29,29,0.2); padding:8px; border-radius:6px; text-align:center;'><small style='color:#f87171; font-weight:bold;'>⚠️ Ejecutando en Vivo - Jefa</small></div>", unsafe_allow_html=True)

# 2. ENCABEZADO PRINCIPAL
ahora_buin = datetime.now(TZ_BUIN).strftime("%d-%m-%Y · %H:%M:%S")
st.markdown(
    f"<div style='border:1px solid #ef4444; background-color:#7f1d1d; border-radius:10px; padding:12px 18px; margin-bottom:15px;'>"
    f"<div style='font-size:1.35rem; font-weight:800; color:#f8fafc;'>🔴 U.L.T.R.O.N IA — Trading Automático · Nodo Buin</div>"
    f"<div style='font-size:0.78rem; font-weight:700; color:#f87171; margin-top:2px;'>"
    f"Módulo de Ejecución en Vivo • Buda.com (CLP) ⇄ Solana DeFi (Phantom/Jupiter) · BUIN · {ahora_buin}</div>"
    f"</div>",
    unsafe_allow_html=True
)

# 3. FILA DE MÉTRICAS SUPERIORES (TARJETAS)
col_m1, col_m2, col_m3, col_m4 = st.columns(4)
with col_m1:
    st.metric(label="Capital Total", value="$7,970,200 CLP", delta="+1.82% hoy")
with col_m2:
    st.metric(label="Beneficio 24h", value="+$142,500 CLP", delta="+$24,100 última hora")
with col_m3:
    st.metric(label="Órdenes Ejecutadas (24h)", value="47", delta="100% API OK")
with col_m4:
    st.metric(label="Ratio de Acierto", value="68.1%", delta="+2.3% vs promedio")

st.markdown("<br>", unsafe_allow_html=True)

# 4. SECCIÓN CENTRAL: GRÁFICO + PANEL DE EJECUCIÓN
col_graf, col_ejec = st.columns([2.1, 1.3])

with col_graf:
    st.markdown("<h5 style='color:#ef4444; margin-bottom:6px;'>📈 BTC/CLP (Buda) / SOL/USDC</h5>", unsafe_allow_html=True)
    with st.container():
        df_chart = generar_datos_grafico()
        st.line_chart(df_chart, height=270, use_container_width=True)

with col_ejec:
    st.markdown("<h5 style='color:#ef4444; margin-bottom:6px;'>📊 EJECUCIÓN EN TIEMPO REAL</h5>", unsafe_allow_html=True)
    
    # Caja Buda
    st.markdown(
        "<div class='modulo-caja' style='border-left: 3px solid #10b981;'>"
        "<span class='status-badge badge-green' style='font-size:0.65rem;'>Última Operación</span><br>"
        "<strong style='font-size:0.95rem; color:#f8fafc;'>COMPRA 0.12 BTC @ Buda.com</strong><br>"
        "<span style='font-size:0.75rem; color:#94a3b8;'>Monto: $85,240,000 CLP/BTC | <span style='color:#10b981;'>Completada (Hace 4m)</span></span>"
        "</div>", unsafe_allow_html=True
    )
    
    # Caja Solana Swap
    st.markdown(
        "<div class='modulo-caja' style='border-left: 3px solid #a855f7;'>"
        "<span class='status-badge badge-purple' style='font-size:0.65rem;'>Swap DeFi</span><br>"
        "<strong style='font-size:0.95rem; color:#f8fafc;'>2.5 SOL ⇄ USDC @ Jupiter Aggregator</strong><br>"
        "<span style='font-size:0.75rem; color:#94a3b8;'>Wallet Phantom • Ruta Óptima | <span style='color:#10b981;'>Completada (Hace 11m)</span></span>"
        "</div>", unsafe_allow_html=True
    )
    
    # Live Order Book
    st.markdown(
        "<div class='modulo-caja'>"
        "<span style='font-size:0.75rem; font-weight:bold; color:#94a3b8;'>Live Order Book (Buda BTC/CLP)</span>"
        "<table class='order-book-table' style='margin-top:6px;'>"
        "<tr style='color:#ef4444;'><td>85,290,000</td><td>0.142 BTC</td><td>Venta</td></tr>"
        "<tr style='color:#ef4444;'><td>85,260,000</td><td>0.085 BTC</td><td>Venta</td></tr>"
        "<tr style='background:rgba(16,185,129,0.1); color:#10b981; font-weight:bold;'><td>85,240,000</td><td>0.005 BTC</td><td>Último Spread</td></tr>"
        "<tr style='color:#10b981;'><td>85,210,000</td><td>0.220 BTC</td><td>Compra</td></tr>"
        "<tr style='color:#10b981;'><td>85,180,000</td><td>0.540 BTC</td><td>Compra</td></tr>"
        "</table>"
        "</div>", unsafe_allow_html=True
    )

st.markdown("<br>", unsafe_allow_html=True)

# 5. SECCIÓN INFERIOR: REGISTRO DE OPERACIONES + CONSOLA DE COMANDOS
col_tabla, col_consola = st.columns([2.1, 1.3])

with col_tabla:
    st.markdown("<h5 style='color:#ef4444; margin-bottom:6px;'>📝 REGISTRO DE OPERACIONES EN VIVO</h5>", unsafe_allow_html=True)
    df_ops = pd.DataFrame(st.session_state.operaciones)
    st.dataframe(
        df_ops,
        hide_index=True,
        use_container_width=True
    )

with col_consola:
    st.markdown("<h5 style='color:#ef4444; margin-bottom:6px;'>💬 CONSOLA DE COMANDOS — ULTRÓN</h5>", unsafe_allow_html=True)
    
    # Contenedor del historial del chat
    caja_chat = st.container(height=140)
    with caja_chat:
        for m in st.session_state.mensajes_ultron:
            if m["rol"] == "usuario":
                st.markdown(f"**Jefa:** `{m['texto']}`")
            else:
                st.markdown(f"<span style='color:#f87171;'>**Ultrón:**</span> {m['texto']}", unsafe_allow_html=True)
    
    # Barra inferior de comando y botón de voz
    c_input, c_mic = st.columns([4.2, 1])
    with c_input:
        cmd_trading = st.text_input(
            "Comando para Ultrón Trading...",
            placeholder="Ej: 'Pausa operaciones' o 'Reporte del día'",
            key="input_cmd_trading",
            label_visibility="collapsed"
        )
    with c_mic:
        btn_mic = st.button("🎙️ Hablar", use_container_width=True)

    if cmd_trading:
        st.session_state.mensajes_ultron.append({"rol": "usuario", "texto": cmd_trading})
        cmd_l = cmd_trading.lower()
        
        if "pausa" in cmd_l or "detener" in cmd_l:
            st.session_state.bot_activo = False
            resp = "⚠️ **Operación de emergencia ejecutada.** He pausado todos los algoritmos de trading en Buda y Solana. Esperando reanudación."
        elif "reporte" in cmd_l or "ganancia" in cmd_l or "balance" in cmd_l:
            resp = "📊 **Reporte de Trading (Nodo Buin):**\n- Capital total: $7,970,200 CLP.\n- Beneficio 24h: +$142,500 CLP (+1.82%).\n- Buda: $4,850,200 CLP.\n- Solana: 18.42 SOL ($3,120 USD)."
        elif "comprar" in cmd_l or "compra" in cmd_l:
            resp = "💸 **Orden manual procesada:** Iniciando análisis de liquidez en Buda.com para ejecución de compra. Confirmando precio de mercado..."
        else:
            resp = f"🤖 Recibido, jefa. Analizando comando: '{cmd_trading}'. Operando en Nodo Buin bajo protocolo automático."
            
        st.session_state.mensajes_ultron.append({"rol": "asistente", "texto": resp})
        st.rerun()
