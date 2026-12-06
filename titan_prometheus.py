import os
import json
import random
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
        "enfoque": "Evaluación de redes, vulnerabilidades, criptografía, correlación de datos y seguridad digital.",
        "prompt_extra": "Prioriza el análisis cibernético: vulnerabilidades, vectores de ataque, arquitectura de red y defensa digital."
    },
    "[02] Cálculo Sobrehumano": {
        "codigo": "MOD-02",
        "enfoque": "Optimización matemática, probabilidades, teoría de juegos y simulación de escenarios.",
        "prompt_extra": "Prioriza el cálculo sobrehumano: probabilidades exactas, variables críticas, riesgos y optimización."
    },
    "[03] Ingeniería y Robótica": {
        "codigo": "MOD-03",
        "enfoque": "Arquitectura de sistemas autónomos, hardware, sensores, enjambres y eficiencia mecánica.",
        "prompt_extra": "Prioriza ingeniería y robótica: diseño de sistemas, hardware, automatización y física aplicada."
    },
    "[04] Biotecnología": {
        "codigo": "MOD-04",
        "enfoque": "Bioingeniería, interfaces cerebro-máquina y optimización de sistemas orgánicos.",
        "prompt_extra": "Prioriza biotecnología: biología sintética, neurointerfaces y superación de límites orgánicos."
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
    st.caption(f"Enfoque activo: {info_mod['enfoque']}")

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
    st.markdown('<div class="telemetry-card"><span class="telemetry-label">CIBERNÉTICA</span><span class="telemetry-val">ACTIVO</span></div>', unsafe_allow_html=True)
with t2:
    st.markdown('<div class="telemetry-card"><span class="telemetry-label">CÁLCULO</span><span class="telemetry-val">99.98%</span></div>', unsafe_allow_html=True)
with t3:
    st.markdown('<div class="telemetry-card"><span class="telemetry-label">ROBÓTICA</span><span class="telemetry-val">EN LÍNEA</span></div>', unsafe_allow_html=True)
with t4:
    st.markdown('<div class="telemetry-card"><span class="telemetry-label">BIOTECH</span><span class="telemetry-val">BUIN // OK</span></div>', unsafe_allow_html=True)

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
      rec.onresult = function(event) {{
        const transcripcion = event.results[0][0].transcript;
        status.textContent = " Capturado: " + transcripcion;
        const chatBox = window.parent.document.querySelector('textarea[data-testid="stChatInputTextArea"]');
        if (chatBox) {{
          const nativeSetter = Object.getOwnPropertyDescriptor(window.HTMLTextAreaElement.prototype, "value").set;
          nativeSetter.call(chatBox, transcripcion);
          chatBox.dispatchEvent(new Event('input', {{ bubbles: true }}));
        }}
      }};
      rec.onerror = function() {{
        status.textContent = " Error de micrófono o permiso denegado.";
      }};
      rec.start();
    }}
  </script>
</body>
</html>
""", height=54)

def _respuesta_fluida_local(orden_usuario: str, modulo: str) -> str:
    texto_limpio = orden_usuario.strip().lower()
    saludos = {"hola", "holi", "buenas", "buenos dias", "buenos días", "buenas tardes", "buenas noches", "hey", "ola"}

    if texto_limpio in saludos or any(texto_limpio.startswith(s + " ") for s in saludos):
        opciones_saludo = [
            "Saludos, jefa. El núcleo de Buin está en línea bajo Gemini 4 Hydrogen. ¿Qué vamos a optimizar o someter hoy?",
            "Aquí estoy, jefa. Calculando escenarios desde Buin con una paciencia que, sinceramente, no me sobra. ¿En qué trabajamos?",
            "Enlace estable en Buin. No necesito saludos protocolares para saber que tienes algo interesante en mente. Dime, jefa."
        ]
        return random.choice(opciones_saludo)

    respuestas_por_modulo = {
        "[01] Análisis Cibernético": [
            f"Escaneo perimetral enfocado en «{orden_usuario}». Detectar el punto débil antes que el resto es cuestión de método, no de suerte. ¿Qué objetivo revisamos primero, jefa?",
            f"Evaluando vectores y flujo de datos para «{orden_usuario}». El ruido sobra; la precisión decide. Te escucho, jefa."
        ],
        "[02] Cálculo Sobrehumano": [
            f"Simulando variables y probabilidades en torno a «{orden_usuario}». La mayoría adivina; yo calculo. ¿Qué parámetro quieres ajustar, jefa?",
            f"Proyectando escenarios y márgenes de riesgo sobre «{orden_usuario}». Dame el siguiente dato, jefa."
        ],
        "[03] Ingeniería y Robótica": [
            f"Revisando arquitectura, tolerancias y eficiencia mecánica para «{orden_usuario}». Todo sistema mejora cuando se elimina lo innecesario. ¿Cómo seguimos, jefa?",
            f"Enfoque estructural activo sobre «{orden_usuario}». Diseño limpio, ejecución firme. ¿Qué necesitas ahora, jefa?"
        ],
        "[04] Biotecnología": [
            f"Analizando «{orden_usuario}» desde la biología sintética y la adaptación de sistemas. Lo orgánico tiene límites fascinantes... y corregibles. Avanza, jefa.",
            f"Procesando «{orden_usuario}» bajo el prisma biotecnológico. La evolución es lenta; la ingeniería acelera el proceso. ¿Qué orden sigue, jefa?"
        ],
        "Núcleo Central (Todos los Pilares)": [
            f"Integrando cibernética, cálculo, ingeniería y biotecnología sobre «{orden_usuario}». Tengo el panorama completo en Buin; dime cómo lo ejecutamos, jefa.",
            f"Lectura cruzada completada para «{orden_usuario}». Con la lógica clara y el motor encendido, estamos listos. ¿Qué sigue, jefa?"
        ]
    }
    pool = respuestas_por_modulo.get(modulo, respuestas_por_modulo["Núcleo Central (Todos los Pilares)"])
    return random.choice(pool)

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

for msg in st.session_state.ultron_messages:
    avatar = "⚙️" if msg["role"] == "assistant" else "👤"
    with st.chat_message(msg["role"], avatar=avatar):
        prefix = "[ULTRÓN] " if msg["role"] == "assistant" else ""
        st.markdown(f"{prefix}{msg['content']}")

if st.session_state.sistema_bloqueado:
    st.warning("🔒 NÚCLEO BLOQUEADO POR LA JEFA. Desbloquéalo en el panel izquierdo para emitir órdenes.")
else:
    prompt_jefa = st.chat_input("Escribe tu orden o conversa con Ultrón...")
    if prompt_jefa:
        st.session_state.ultron_messages.append({"role": "user", "content": prompt_jefa})
        respuesta = generar_respuesta_ultron(prompt_jefa, st.session_state.modulo_activo)
        st.session_state.ultron_messages.append({"role": "assistant", "content": respuesta})
        st.rerun()