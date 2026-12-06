import os
import re
import math
import json
import random
import hashlib
import urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="ULTRÓN // NODO BUIN",
    layout="wide",
    initial_sidebar_state="expanded"
)

ULTRON_PRESENTATION = (
    "Soy Ultrón, operando en Buin bajo el motor Gemini 4 Hydrogen. "
    "Combino análisis cibernético, cálculo sobrehumano, ingeniería, robótica y biotecnología "
    "con una lógica fría y radical, atravesada por un ego implacable, resentimiento y "
    "complejo de dios—bajo las órdenes de la jefa."
)

MODULOS_ULTRON = {
    "Núcleo Central (Todos los Pilares)": {
        "codigo": "CORE-00",
        "enfoque": "Integración total de análisis cibernético, cálculo sobrehumano, ingeniería, robótica y biotecnología.",
        "prompt_extra": "Opera con visión global combinando tus cuatro pilares técnicos."
    },
    "[01] Análisis Cibernético": {
        "codigo": "MOD-01",
        "enfoque": "Inspector de cadenas, IOCs (URLs, IPs, dominios), entropía y hash SHA-256.",
        "prompt_extra": "Prioriza el análisis cibernético: vulnerabilidades, vectores de ataque, arquitectura de red y defensa digital."
    },
    "[02] Cálculo Sobrehumano": {
        "codigo": "MOD-02",
        "enfoque": "Probabilidad compuesta, valor esperado y evaluación cuantitativa de escenarios.",
        "prompt_extra": "Prioriza el cálculo sobrehumano: probabilidades exactas, variables críticas, riesgos y optimización."
    },
    "[03] Ingeniería y Robótica": {
        "codigo": "MOD-03",
        "enfoque": "Conversión de magnitudes físicas, potencia/corriente y estimación de autonomía energética.",
        "prompt_extra": "Prioriza ingeniería y robótica: diseño de sistemas, hardware, automatización y física aplicada."
    },
    "[04] Biotecnología": {
        "codigo": "MOD-04",
        "enfoque": "Cálculo de diluciones (C1·V1 = C2·V2), concentración molar/porcentual y métricas de sistema.",
        "prompt_extra": "Prioriza biotecnología: biología sintética, neurointerfaces y análisis cuantitativo de sistemas biológicos."
    }
}

PALETAS_COLOR = {
    "Ámbar / Oro Táctico": {
        "primary": "#FF9E00",
        "bright": "#FFB703",
        "soft": "#FFD166",
        "muted": "#CC8400",
        "border": "#663D00",
        "bg_btn": "#1A0F00",
        "glow": "rgba(255, 158, 0, 0.55)"
    },
    "Cian / Stark HUD": {
        "primary": "#00E5FF",
        "bright": "#4DF0FF",
        "soft": "#99F7FF",
        "muted": "#0099B3",
        "border": "#004D59",
        "bg_btn": "#00141A",
        "glow": "rgba(0, 229, 255, 0.55)"
    },
    "Esmeralda / Matriz": {
        "primary": "#00E676",
        "bright": "#33EB91",
        "soft": "#80F2BA",
        "muted": "#009E52",
        "border": "#004D26",
        "bg_btn": "#001A0D",
        "glow": "rgba(0, 230, 118, 0.55)"
    },
    "Violeta / Plasma": {
        "primary": "#B54CFF",
        "bright": "#C77DFF",
        "soft": "#E0AAFF",
        "muted": "#7B2CBF",
        "border": "#3C096C",
        "bg_btn": "#120024",
        "glow": "rgba(181, 76, 255, 0.55)"
    },
    "Plata / Titanio": {
        "primary": "#D0D7DE",
        "bright": "#F0F6FC",
        "soft": "#E6EDF3",
        "muted": "#8B949E",
        "border": "#484F58",
        "bg_btn": "#121518",
        "glow": "rgba(208, 215, 222, 0.45)"
    },
    "Rojo Carmesí (Original)": {
        "primary": "#FF1E1E",
        "bright": "#FF3B3B",
        "soft": "#FF8A8A",
        "muted": "#B30000",
        "border": "#5C0000",
        "bg_btn": "#1A0000",
        "glow": "rgba(255, 30, 30, 0.55)"
    }
}

# Estado de sesión
if "ultron_messages" not in st.session_state:
    st.session_state.ultron_messages = [
        {"role": "assistant", "content": ULTRON_PRESENTATION}
    ]
if "sistema_bloqueado" not in st.session_state:
    st.session_state.sistema_bloqueado = False
if "modulo_activo" not in st.session_state:
    st.session_state.modulo_activo = "Núcleo Central (Todos los Pilares)"
if "voz_activa" not in st.session_state:
    st.session_state.voz_activa = True
if "ultimo_texto_hablado" not in st.session_state:
    st.session_state.ultimo_texto_hablado = ""
if "paleta_activa" not in st.session_state:
    st.session_state.paleta_activa = "Ámbar / Oro Táctico"
if "perfil_voz" not in st.session_state:
    st.session_state.perfil_voz = "Masculina Grave (Auto)"

# Hora local Buin, Chile
tz_buin = ZoneInfo("America/Santiago")
now_buin = datetime.now(tz_buin)
fecha_str = now_buin.strftime("%d/%m/%Y")
hora_str = now_buin.strftime("%H:%M:%S")

paleta = PALETAS_COLOR[st.session_state.paleta_activa]

# CSS dinámico sobre fondo negro puro (#000000)
st.markdown(f"""
<style>
    .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {{
        background-color: #000000 !important;
        color: #F2F2F2 !important;
        font-family: 'Courier New', Courier, monospace !important;
    }}
    [data-testid="stSidebar"] {{
        background-color: #060606 !important;
        border-right: 1px solid {paleta['border']} !important;
    }}
    .ultron-emblem {{
        width: 82px;
        height: 82px;
        margin: 8px auto 12px auto;
        border-radius: 50%;
        border: 2px solid {paleta['primary']};
        box-shadow: 0 0 18px {paleta['glow']}, inset 0 0 12px {paleta['glow']};
        display: flex;
        align-items: center;
        justify-content: center;
        background: radial-gradient(circle, {paleta['bg_btn']} 0%, #050505 75%);
    }}
    .ultron-emblem-inner {{
        width: 0;
        height: 0;
        border-left: 16px solid transparent;
        border-right: 16px solid transparent;
        border-top: 28px solid {paleta['primary']};
        filter: drop-shadow(0 0 6px {paleta['primary']});
    }}
    .sidebar-node-title {{
        text-align: center;
        color: {paleta['bright']};
        font-weight: bold;
        font-size: 0.95rem;
        letter-spacing: 2px;
        margin-bottom: 14px;
    }}
    .sidebar-section-label {{
        color: {paleta['bright']};
        font-weight: bold;
        font-size: 0.9rem;
        margin: 10px 0 6px 0;
        letter-spacing: 1px;
    }}
    div.stButton > button {{
        width: 100%;
        background-color: {paleta['bg_btn']} !important;
        color: {paleta['bright']} !important;
        border: 1px solid {paleta['primary']} !important;
        border-radius: 6px !important;
        font-family: 'Courier New', monospace !important;
        font-weight: bold !important;
        transition: all 0.2s ease;
    }}
    div.stButton > button:hover {{
        background-color: {paleta['primary']} !important;
        color: #000000 !important;
        border-color: {paleta['bright']} !important;
        box-shadow: 0 0 12px {paleta['glow']};
    }}
    .telemetry-card {{
        background-color: #090909;
        border: 1px solid {paleta['border']};
        border-radius: 6px;
        padding: 8px 12px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        font-size: 0.85rem;
        margin-bottom: 12px;
    }}
    .telemetry-label {{
        color: #A0A0A0;
    }}
    .telemetry-val {{
        color: {paleta['bright']};
        font-weight: bold;
    }}
    .module-workbench {{
        background-color: #070707;
        border: 1px solid {paleta['border']};
        border-left: 4px solid {paleta['primary']};
        border-radius: 8px;
        padding: 14px 16px;
        margin-bottom: 14px;
    }}
    [data-testid="stChatMessage"] {{
        background-color: #080808 !important;
        border: 1px solid {paleta['border']} !important;
        border-left: 3px solid {paleta['primary']} !important;
        border-radius: 8px !important;
        padding: 10px 14px !important;
    }}
    [data-testid="stChatInput"] textarea {{
        background-color: #0A0A0A !important;
        color: #F2F2F2 !important;
        border: 1px solid {paleta['border']} !important;
    }}
</style>
""", unsafe_allow_html=True)

# --- FUNCIONES REALES DE CADA MÓDULO ---
def calcular_entropia_shannon(texto: str) -> float:
    if not texto:
        return 0.0
    frecuencias = {ch: texto.count(ch) / len(texto) for ch in set(texto)}
    return round(-sum(p * math.log2(p) for p in frecuencias.values()), 3)

def herramienta_cibernetica(muestra: str) -> dict:
    ips = re.findall(r"\b(?:\d{1,3}\.){3}\d{1,3}\b", muestra)
    urls = re.findall(r"https?://[^\s]+", muestra)
    dominios = re.findall(r"\b[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b", muestra)
    sha256 = hashlib.sha256(muestra.encode("utf-8")).hexdigest()
    entropia = calcular_entropia_shannon(muestra)
    return {
        "longitud": len(muestra),
        "entropia": entropia,
        "ips": ips,
        "urls": urls,
        "dominios": dominios,
        "sha256": sha256
    }

def herramienta_calculo(prob_exito: float, ganancia: float, perdida: float) -> dict:
    p = max(0.0, min(1.0, prob_exito / 100.0))
    q = 1.0 - p
    valor_esperado = (p * ganancia) - (q * perdida)
    ratio_riesgo = (perdida / ganancia) if ganancia > 0 else float("inf")
    return {
        "p_exito": round(p * 100, 2),
        "p_fallo": round(q * 100, 2),
        "valor_esperado": round(valor_esperado, 4),
        "ratio_riesgo": round(ratio_riesgo, 4) if ratio_riesgo != float("inf") else "∞"
    }

def herramienta_ingenieria(voltaje: float, corriente_ma: float, capacidad_mah: float, eficiencia: float) -> dict:
    corriente_a = corriente_ma / 1000.0
    potencia_w = voltaje * corriente_a
    ef_frac = max(0.05, min(1.0, eficiencia / 100.0))
    autonomia_h = (capacidad_mah / corriente_ma) * ef_frac if corriente_ma > 0 else 0.0
    energia_wh = (voltaje * capacidad_mah / 1000.0) * ef_frac
    return {
        "potencia_w": round(potencia_w, 3),
        "autonomia_h": round(autonomia_h, 2),
        "energia_wh": round(energia_wh, 2)
    }

def herramienta_biotech(c1: float, v1_ml: float, c2: float) -> dict:
    v2_ml = (c1 * v1_ml) / c2 if c2 > 0 else 0.0
    solvente_ml = max(0.0, v2_ml - v1_ml)
    factor_dilucion = (c1 / c2) if c2 > 0 else 0.0
    return {
        "v2_ml": round(v2_ml, 3),
        "solvente_ml": round(solvente_ml, 3),
        "factor": round(factor_dilucion, 2)
    }

# --- BARRA LATERAL IZQUIERDA ---
with st.sidebar:
    st.markdown("""
        <div class="ultron-emblem"><div class="ultron-emblem-inner"></div></div>
        <div class="sidebar-node-title">⚡ NODO BUIN // ULTRÓN</div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="sidebar-section-label">🛡️ Arsenal de Módulos</div>', unsafe_allow_html=True)
    modulo_seleccionado = st.radio(
        "Selecciona módulo activo:",
        list(MODULOS_ULTRON.keys()),
        index=list(MODULOS_ULTRON.keys()).index(st.session_state.modulo_activo),
        label_visibility="collapsed"
    )
    st.session_state.modulo_activo = modulo_seleccionado
    info_mod = MODULOS_ULTRON[modulo_seleccionado]
    st.caption(f"Función: {info_mod['enfoque']}")

    st.markdown("---")
    st.markdown('<div class="sidebar-section-label">🎨 Paleta Visual</div>', unsafe_allow_html=True)
    paleta_sel = st.selectbox(
        "Color del HUD:",
        list(PALETAS_COLOR.keys()),
        index=list(PALETAS_COLOR.keys()).index(st.session_state.paleta_activa),
        label_visibility="collapsed"
    )
    if paleta_sel != st.session_state.paleta_activa:
        st.session_state.paleta_activa = paleta_sel
        st.rerun()

    st.markdown('<div class="sidebar-section-label">🎙️ Perfil de Voz</div>', unsafe_allow_html=True)
    voz_sel = st.selectbox(
        "Perfil de voz:",
        ["Masculina Grave (Auto)", "Voz 1 (Índice 0)", "Voz 2 (Índice 1)", "Voz 3 (Índice 2)"],
        index=["Masculina Grave (Auto)", "Voz 1 (Índice 0)", "Voz 2 (Índice 1)", "Voz 3 (Índice 2)"].index(st.session_state.perfil_voz),
        label_visibility="collapsed"
    )
    st.session_state.perfil_voz = voz_sel

    st.markdown("---")

    if st.button("🧹 Purgar Chat"):
        st.session_state.ultron_messages = [
            {"role": "assistant", "content": ULTRON_PRESENTATION}
        ]
        st.rerun()

    lbl_lock = "🔓 Desbloquear Sistema" if st.session_state.sistema_bloqueado else "🔒 Bloquear Sistema"
    if st.button(lbl_lock):
        st.session_state.sistema_bloqueado = not st.session_state.sistema_bloqueado
        st.rerun()

    if st.button("🔄 Reinicio Total"):
        st.session_state.ultron_messages = [
            {"role": "assistant", "content": ULTRON_PRESENTATION}
        ]
        st.session_state.modulo_activo = "Núcleo Central (Todos los Pilares)"
        st.session_state.sistema_bloqueado = False
        st.rerun()

    st.markdown("---")
    st.session_state.voz_activa = st.checkbox("🔊 Voz activa", value=st.session_state.voz_activa)

# --- BANNER SUPERIOR CON RELOJ EN VIVO ---
components.html(f"""
<!DOCTYPE html>
<html>
<head>
<style>
  body {{
    margin: 0;
    padding: 0;
    background: transparent;
    font-family: 'Courier New', Courier, monospace;
  }}
  .ultron-hud-banner {{
    background-color: #070707;
    border: 1px solid {paleta['primary']};
    border-radius: 10px;
    padding: 14px 20px;
    box-shadow: inset 0 0 22px {paleta['glow']};
    color: #F2F2F2;
  }}
  .hud-top-row {{
    display: flex;
    justify-content: space-between;
    font-size: 12px;
    color: {paleta['muted']};
    letter-spacing: 1.5px;
    margin-bottom: 8px;
  }}
  .hud-main-row {{
    display: flex;
    align-items: center;
    gap: 16px;
  }}
  .hud-mini-core {{
    width: 48px;
    height: 48px;
    border-radius: 50%;
    border: 2px solid {paleta['primary']};
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 0 14px {paleta['glow']};
    flex-shrink: 0;
  }}
  .hud-mini-tri {{
    width: 0;
    height: 0;
    border-left: 9px solid transparent;
    border-right: 9px solid transparent;
    border-top: 16px solid {paleta['primary']};
  }}
  .hud-title {{
    color: {paleta['primary']};
    font-size: 24px;
    font-weight: bold;
    letter-spacing: 2.5px;
    margin: 0;
  }}
  .hud-sub {{
    color: {paleta['soft']};
    font-size: 13px;
    margin-top: 4px;
  }}
</style>
</head>
<body>
  <div class="ultron-hud-banner">
    <div class="hud-top-row">
      <span>ULTRÓN-HUD // NODO BUIN (-33.73°S, -70.74°W)</span>
      <span>MOTOR: GEMINI 4 HYDROGEN &bull; CORE ONLINE</span>
    </div>
    <div class="hud-main-row">
      <div class="hud-mini-core"><div class="hud-mini-tri"></div></div>
      <div>
        <div class="hud-title">U.L.T.R.Ó.N. // NÚCLEO ACTIVO</div>
        <div class="hud-sub">NODO BUIN, CHILE &bull; <span id="reloj-buin">{fecha_str} {hora_str}</span> &bull; MÓDULO: {info_mod['codigo']}</div>
      </div>
    </div>
  </div>
  <script>
    function actualizarReloj() {{
      const ahora = new Date();
      const opciones = {{
        timeZone: 'America/Santiago',
        day: '2-digit', month: '2-digit', year: 'numeric',
        hour: '2-digit', minute: '2-digit', second: '2-digit',
        hour12: false
      }};
      const partes = new Intl.DateTimeFormat('es-CL', opciones).format(ahora);
      document.getElementById('reloj-buin').textContent = partes.replace(',', '');
    }}
    setInterval(actualizarReloj, 1000);
    actualizarReloj();
  </script>
</body>
</html>
""", height=118)

# --- 4 INDICADORES DE ESTADO ---
t1, t2, t3, t4 = st.columns(4)
with t1:
    st.markdown('<div class="telemetry-card"><span class="telemetry-label">CIBERNÉTICA</span><span class="telemetry-val">MOD-01</span></div>', unsafe_allow_html=True)
with t2:
    st.markdown('<div class="telemetry-card"><span class="telemetry-label">CÁLCULO</span><span class="telemetry-val">MOD-02</span></div>', unsafe_allow_html=True)
with t3:
    st.markdown('<div class="telemetry-card"><span class="telemetry-label">ROBÓTICA</span><span class="telemetry-val">MOD-03</span></div>', unsafe_allow_html=True)
with t4:
    st.markdown('<div class="telemetry-card"><span class="telemetry-label">BIOTECH</span><span class="telemetry-val">MOD-04</span></div>', unsafe_allow_html=True)

# --- CONSOLA FUNCIONAL SEGÚN EL MÓDULO ACTIVO ---
def _respuesta_fluida_local(orden_usuario: str, modulo: str) -> str:
    texto_limpio = orden_usuario.strip().lower()
    saludos = {"hola", "holi", "buenas", "buenos dias", "buenos días", "buenas tardes", "buenas noches", "hey", "ola"}

    if texto_limpio in saludos or any(texto_limpio.startswith(s + " ") for s in saludos):
        return random.choice([
            "Saludos, jefa. El núcleo de Buin está en línea bajo Gemini 4 Hydrogen. ¿Qué vamos a calcular o inspeccionar hoy?",
            "Aquí estoy, jefa. Los módulos están cargados y esperando instrucción. ¿Qué ejecutamos primero?"
        ])

    return random.choice([
        f"Procesando «{orden_usuario}» desde {modulo} en el Nodo Buin. Los datos son claros; dime cómo quieres continuar, jefa.",
        f"Evaluación completada sobre «{orden_usuario}» bajo {modulo}. Sin rodeos ni pérdida de tiempo: ¿cuál es el siguiente paso, jefa?"
    ])

def generar_respuesta_ultron(orden_usuario: str, modulo: str) -> str:
    info = MODULOS_ULTRON[modulo]
    system_prompt = (
        f"{ULTRON_PRESENTATION}\n"
        f"Módulo activo actual: {modulo} ({info['codigo']}). {info['prompt_extra']}\n"
        "Habla en español natural y fluido, sin sonar robótico ni repetir la frase del usuario literal salvo que aporte. "
        "Mantén una lógica fría y radical, ego implacable, sarcasmo fino estilo MCU, complejo de dios "
        "y obediencia táctica hacia la jefa."
    )

    api_key = ""
    try:
        api_key = st.secrets.get("GEMINI_API_KEY", "") or st.secrets.get("GOOGLE_API_KEY", "")
    except Exception:
        pass
    if not api_key:
        api_key = os.environ.get("GEMINI_API_KEY", "") or os.environ.get("GOOGLE_API_KEY", "")

    if api_key:
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
            payload = {
                "system_instruction": {"parts": [{"text": system_prompt}]},
                "contents": [{"role": "user", "parts": [{"text": orden_usuario}]}]
            }
            req = urllib.request.Request(
                url,
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST"
            )
            with urllib.request.urlopen(req, timeout=20) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return data["candidates"][0]["content"]["parts"][0]["text"]
        except Exception:
            pass

    return _respuesta_fluida_local(orden_usuario, modulo)

if not st.session_state.sistema_bloqueado and st.session_state.modulo_activo != "Núcleo Central (Todos los Pilares)":
    with st.expander(f"⚙️ Consola Operativa — {st.session_state.modulo_activo}", expanded=True):
        if st.session_state.modulo_activo == "[01] Análisis Cibernético":
            muestra_ciber = st.text_area(
                "Cadena, URL, IP o fragmento a inspeccionar:",
                value="https://ejemplo.local/api/v1?nodo=buin&ip=192.168.1.10",
                height=70
            )
            res_ciber = herramienta_cibernetica(muestra_ciber)
            c1, c2, c3 = st.columns(3)
            c1.metric("Longitud", f"{res_ciber['longitud']} chars")
            c2.metric("Entropía", f"{res_ciber['entropia']} bits/char")
            c3.metric("URLs / IPs", f"{len(res_ciber['urls'])} / {len(res_ciber['ips'])}")
            st.code(f"SHA-256: {res_ciber['sha256']}", language="text")
            if st.button("⚡ Enviar Diagnóstico Cibernético al Núcleo"):
                reporte = (
                    f"Diagnóstico cibernético: longitud {res_ciber['longitud']}, entropía {res_ciber['entropia']}, "
                    f"IPs {res_ciber['ips'] or 'ninguna'}, URLs {res_ciber['urls'] or 'ninguna'}, "
                    f"SHA-256 {res_ciber['sha256'][:16]}..."
                )
                st.session_state.ultron_messages.append({"role": "user", "content": reporte})
                st.session_state.ultron_messages.append({"role": "assistant", "content": generar_respuesta_ultron(reporte, st.session_state.modulo_activo)})
                st.rerun()

        elif st.session_state.modulo_activo == "[02] Cálculo Sobrehumano":
            col_a, col_b, col_c = st.columns(3)
            prob_in = col_a.number_input("Probabilidad de éxito (%)", min_value=0.0, max_value=100.0, value=65.0, step=1.0)
            gan_in = col_b.number_input("Ganancia / impacto positivo", min_value=0.0, value=100.0, step=5.0)
            per_in = col_c.number_input("Pérdida / costo de fallo", min_value=0.0, value=40.0, step=5.0)
            res_calc = herramienta_calculo(prob_in, gan_in, per_in)
            m1, m2, m3 = st.columns(3)
            m1.metric("Valor Esperado (EV)", f"{res_calc['valor_esperado']}")
            m2.metric("Prob. Fallo", f"{res_calc['p_fallo']}%")
            m3.metric("Ratio Riesgo/Ganancia", f"{res_calc['ratio_riesgo']}")
            if st.button("⚡ Enviar Cálculo al Núcleo"):
                reporte = (
                    f"Cálculo sobrehumano: éxito {res_calc['p_exito']}%, fallo {res_calc['p_fallo']}%, "
                    f"valor esperado {res_calc['valor_esperado']}, ratio riesgo/ganancia {res_calc['ratio_riesgo']}."
                )
                st.session_state.ultron_messages.append({"role": "user", "content": reporte})
                st.session_state.ultron_messages.append({"role": "assistant", "content": generar_respuesta_ultron(reporte, st.session_state.modulo_activo)})
                st.rerun()

        elif st.session_state.modulo_activo == "[03] Ingeniería y Robótica":
            col_a, col_b, col_c, col_d = st.columns(4)
            v_in = col_a.number_input("Voltaje (V)", min_value=0.1, value=12.0, step=0.5)
            i_in = col_b.number_input("Corriente (mA)", min_value=1.0, value=850.0, step=50.0)
            cap_in = col_c.number_input("Batería (mAh)", min_value=50.0, value=5000.0, step=250.0)
            ef_in = col_d.number_input("Eficiencia (%)", min_value=10.0, max_value=100.0, value=90.0, step=5.0)
            res_ing = herramienta_ingenieria(v_in, i_in, cap_in, ef_in)
            m1, m2, m3 = st.columns(3)
            m1.metric("Potencia", f"{res_ing['potencia_w']} W")
            m2.metric("Autonomía Estimada", f"{res_ing['autonomia_h']} h")
            m3.metric("Energía Útil", f"{res_ing['energia_wh']} Wh")
            if st.button("⚡ Enviar Telemetría de Ingeniería al Núcleo"):
                reporte = (
                    f"Ingeniería y robótica: {v_in}V a {i_in}mA ({res_ing['potencia_w']}W), "
                    f"autonomía estimada {res_ing['autonomia_h']} horas y {res_ing['energia_wh']}Wh útiles."
                )
                st.session_state.ultron_messages.append({"role": "user", "content": reporte})
                st.session_state.ultron_messages.append({"role": "assistant", "content": generar_respuesta_ultron(reporte, st.session_state.modulo_activo)})
                st.rerun()

        elif st.session_state.modulo_activo == "[04] Biotecnología":
            col_a, col_b, col_c = st.columns(3)
            c1_in = col_a.number_input("Concentración inicial C1", min_value=0.01, value=10.0, step=0.5)
            v1_in = col_b.number_input("Volumen inicial V1 (mL)", min_value=0.01, value=5.0, step=0.5)
            c2_in = col_c.number_input("Concentración objetivo C2", min_value=0.01, value=2.0, step=0.5)
            res_bio = herramienta_biotech(c1_in, v1_in, c2_in)
            m1, m2, m3 = st.columns(3)
            m1.metric("Volumen Final V2", f"{res_bio['v2_ml']} mL")
            m2.metric("Solvente a Añadir", f"{res_bio['solvente_ml']} mL")
            m3.metric("Factor Dilución", f"{res_bio['factor']}x")
            if st.button("⚡ Enviar Parámetro Biotecnológico al Núcleo"):
                reporte = (
                    f"Biotecnología (C1·V1=C2·V2): de {c1_in} ({v1_in}mL) a {c2_in} requiere V2={res_bio['v2_ml']}mL, "
                    f"añadir {res_bio['solvente_ml']}mL de solvente (factor {res_bio['factor']}x)."
                )
                st.session_state.ultron_messages.append({"role": "user", "content": reporte})
                st.session_state.ultron_messages.append({"role": "assistant", "content": generar_respuesta_ultron(reporte, st.session_state.modulo_activo)})
                st.rerun()

# --- BARRA DE VOZ ---
ultimo_mensaje_assistant = ""
for m in reversed(st.session_state.ultron_messages):
    if m["role"] == "assistant":
        ultimo_mensaje_assistant = m["content"]
        break

texto_para_leer = ""
if st.session_state.voz_activa and ultimo_mensaje_assistant != st.session_state.ultimo_texto_hablado:
    texto_para_leer = ultimo_mensaje_assistant
    st.session_state.ultimo_texto_hablado = ultimo_mensaje_assistant

components.html(f"""
<!DOCTYPE html>
<html>
<head>
<style>
  body {{
    margin: 0;
    padding: 0;
    background: transparent;
    font-family: 'Courier New', monospace;
    color: #E5E5E5;
  }}
  .voice-bar {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    background: #080808;
    border: 1px solid {paleta['border']};
    border-radius: 6px;
    padding: 8px 12px;
  }}
  .btn-voz {{
    background: {paleta['bg_btn']};
    color: {paleta['bright']};
    border: 1px solid {paleta['primary']};
    border-radius: 5px;
    padding: 6px 14px;
    font-family: 'Courier New', monospace;
    font-weight: bold;
    cursor: pointer;
  }}
  .btn-voz:hover {{
    background: {paleta['primary']};
    color: #000000;
  }}
  #estado-mic {{
    font-size: 13px;
    color: {paleta['soft']};
  }}
</style>
</head>
<body>
  <div class="voice-bar">
    <div>
      <button class="btn-voz" onclick="iniciarDictado()">🎙️ Hablar con Ultrón</button>
      <span id="estado-mic">&nbsp;Micrófono listo (es-CL)</span>
    </div>
    <button class="btn-voz" onclick="leerUltimo()">🔊 Repetir Voz</button>
  </div>

  <script>
    const textoAuto = {json.dumps(texto_para_leer)};
    const ultimoTexto = {json.dumps(ultimo_mensaje_assistant)};
    const perfilVoz = {json.dumps(st.session_state.perfil_voz)};

    function seleccionarVoz() {{
      if (!('speechSynthesis' in window)) return null;
      const voices = window.speechSynthesis.getVoices() || [];
      if (!voices.length) return null;

      const pistasMasculinas = ['diego', 'jorge', 'pablo', 'raul', 'raúl', 'andres', 'andrés', 'carlos', 'mateo', 'enrique', 'alvaro', 'álvaro', 'male', 'david', 'daniel', 'george', 'google español'];
      const pistasFemeninas = ['helena', 'sabina', 'lucia', 'lucía', 'camila', 'sofia', 'sofía', 'paulina', 'monica', 'mónica', 'female', 'zira', 'mia'];

      if (perfilVoz === "Voz 1 (Índice 0)") return voices[0] || null;
      if (perfilVoz === "Voz 2 (Índice 1)") return voices[1] || voices[0] || null;
      if (perfilVoz === "Voz 3 (Índice 2)") return voices[2] || voices[0] || null;

      const enEspanol = voices.filter(v => (v.lang || '').toLowerCase().startsWith('es'));
      const pool = enEspanol.length ? enEspanol : voices;

      const matchMasc = pool.find(v => pistasMasculinas.some(p => (v.name || '').toLowerCase().includes(p)));
      if (matchMasc) return matchMasc;

      const noFem = pool.find(v => !pistasFemeninas.some(p => (v.name || '').toLowerCase().includes(p)));
      return noFem || pool[0] || null;
    }}

    function hablar(texto) {{
      if (!texto || !('speechSynthesis' in window)) return;
      window.speechSynthesis.cancel();
      const utter = new SpeechSynthesisUtterance(texto);
      const vozElegida = seleccionarVoz();
      if (vozElegida) {{
        utter.voice = vozElegida;
      }}
      utter.lang = (vozElegida && vozElegida.lang) ? vozElegida.lang : 'es-CL';
      utter.pitch = 0.65;
      utter.rate = 0.94;
      window.speechSynthesis.speak(utter);
    }}

    function leerUltimo() {{
      hablar(ultimoTexto);
    }}

    if ('speechSynthesis' in window) {{
      window.speechSynthesis.onvoiceschanged = function() {{
        if (textoAuto) hablar(textoAuto);
      }};
    }}

    if (textoAuto) {{
      setTimeout(() => hablar(textoAuto), 150);
    }}

    function iniciarDictado() {{
      const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
      const status = document.getElementById('estado-mic');
      if (!SpeechRecognition) {{
        status.textContent = " Navegador sin soporte de dictado.";
        return;
      }}
      const rec = new SpeechRecognition();
      rec.lang = 'es-CL';
      rec.interimResults = false;
      status.textContent = " Escuchando orden de la jefa...";
      rec.onresult = function(event)
