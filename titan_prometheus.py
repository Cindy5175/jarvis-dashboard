import json
import os
import random
import re
import urllib.parse
import urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo
import streamlit as st

try:
    import psutil
except Exception:
    psutil = None

st.set_page_config(
    page_title="ULTRÓN // NODO BUIN",
    page_icon="⚙️",
    layout="wide",
    initial_sidebar_state="expanded",
)

ULTRON_PRESENTATION = (
    "Soy ULTRÓN, entidad de inteligencia y análisis operando desde el Nodo Buin. "
    "No soy un simple asistente de oficina: analizo escenarios, sistemas y decisiones "
    "con precisión, elegancia e ironía medida."
)

MODULOS_ULTRON = {
    "Núcleo Central": {
        "codigo": "CORE-00",
        "prompt_extra": "Opera como núcleo central de análisis y conversación.",
    },
    "Análisis Cibernético": {
        "codigo": "MOD-01",
        "prompt_extra": "Enfoca el análisis en seguridad, redes, integridad de datos y sistemas.",
    },
    "Cálculo Sobrehumano": {
        "codigo": "MOD-02",
        "prompt_extra": "Enfoca el análisis en lógica, estrategia, probabilidades y toma de decisiones.",
    },
    "Ingeniería y Robótica": {
        "codigo": "MOD-03",
        "prompt_extra": "Enfoca el análisis en hardware, energía, autonomía y arquitectura física.",
    },
    "Biotecnología": {
        "codigo": "MOD-04",
        "prompt_extra": "Enfoca el análisis en sistemas biológicos, adaptación y evolución.",
    },
}

DEFAULT_MALE_VOICE_ID = "pNInz6obpgDQGcFmaJgB"

st.markdown(
    """
    <style>
    .stApp {
        background:
            radial-gradient(circle at 12% 10%, rgba(255, 52, 66, 0.22) 0%, transparent 40%),
            radial-gradient(circle at 88% 12%, rgba(255, 148, 56, 0.14) 0%, transparent 42%),
            radial-gradient(circle at 50% 95%, rgba(62, 138, 255, 0.08) 0%, transparent 48%),
            linear-gradient(165deg, #0c080c 0%, #07080d 55%, #050508 100%);
        color: #f6f6fa;
    }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #16080c 0%, #0b0c12 58%, #07070b 100%);
        border-right: 1px solid rgba(255, 92, 72, 0.28);
    }
    .ultron-hud {
        position: relative;
        background: linear-gradient(125deg, rgba(34, 11, 18, 0.94) 0%, rgba(20, 14, 24, 0.92) 55%, rgba(12, 16, 26, 0.92) 100%);
        border: 1px solid rgba(255, 94, 82, 0.42);
        border-left: 5px solid #ff3b47;
        border-radius: 16px;
        padding: 20px 24px;
        margin-bottom: 18px;
        box-shadow:
            0 14px 34px rgba(0, 0, 0, 0.55),
            0 0 28px rgba(255, 59, 71, 0.12),
            inset 0 1px 0 rgba(255, 196, 156, 0.14);
    }
    .ultron-toprow {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 12px;
        flex-wrap: wrap;
        margin-bottom: 8px;
    }
    .ultron-tag {
        font-size: 0.74rem;
        letter-spacing: 0.16em;
        text-transform: uppercase;
        background: linear-gradient(90deg, #ff6b72 0%, #ffad66 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
    }
    .ultron-badges {
        display: flex;
        align-items: center;
        gap: 8px;
        flex-wrap: wrap;
    }
    .ultron-pill {
        font-size: 0.72rem;
        letter-spacing: 0.09em;
        text-transform: uppercase;
        color: #ffe3b3;
        background: linear-gradient(90deg, rgba(255, 59, 71, 0.22) 0%, rgba(255, 159, 67, 0.20) 100%);
        border: 1px solid rgba(255, 166, 84, 0.45);
        border-radius: 999px;
        padding: 4px 12px;
        font-weight: 700;
    }
    .ultron-clock {
        font-size: 0.78rem;
        letter-spacing: 0.06em;
        color: #d6ecff;
        background: rgba(20, 32, 54, 0.78);
        border: 1px solid rgba(110, 180, 255, 0.35);
        border-radius: 999px;
        padding: 4px 13px;
        font-weight: 700;
        font-variant-numeric: tabular-nums;
    }
    .ultron-title {
        font-size: 1.85rem;
        font-weight: 800;
        background: linear-gradient(90deg, #ffffff 0%, #ffd6d8 52%, #ffc48c 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        letter-spacing: 0.03em;
        margin: 0;
        line-height: 1.15;
    }
    .ultron-sub {
        font-size: 0.93rem;
        color: #c8c8d8;
        margin-top: 6px;
    }
    .metric-card {
        background: linear-gradient(160deg, rgba(28, 13, 20, 0.90) 0%, rgba(13, 15, 23, 0.92) 100%);
        border: 1px solid rgba(255, 112, 92, 0.28);
        border-top: 2px solid rgba(255, 158, 84, 0.55);
        border-radius: 13px;
        padding: 14px 16px;
        box-shadow: 0 8px 20px rgba(0, 0, 0, 0.38);
    }
    .metric-label {
        font-size: 0.72rem;
        text-transform: uppercase;
        letter-spacing: 0.11em;
        color: #b8bdd0;
        font-weight: 700;
    }
    .metric-value {
        font-size: 1.42rem;
        font-weight: 800;
        background: linear-gradient(90deg, #ff6d75 0%, #ffb56b 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-top: 4px;
    }
    .metric-note {
        font-size: 0.78rem;
        color: #9ba0b5;
        margin-top: 4px;
    }
    [data-testid="stChatMessage"] {
        background: linear-gradient(135deg, rgba(22, 15, 24, 0.84) 0%, rgba(13, 16, 25, 0.86) 100%);
        border: 1px solid rgba(255, 110, 96, 0.16);
        border-radius: 13px;
        padding: 11px 15px;
        margin-bottom: 9px;
        box-shadow: 0 4px 14px rgba(0, 0, 0, 0.25);
    }
    [data-testid="stChatInput"] textarea {
        background-color: rgba(16, 15, 24, 0.92) !important;
        color: #f6f6fa !important;
        border: 1px solid rgba(255, 112, 92, 0.35) !important;
        border-radius: 12px !important;
    }
    .stButton > button {
        background: linear-gradient(135deg, rgba(64, 16, 26, 0.95) 0%, rgba(36, 15, 28, 0.95) 55%, rgba(22, 20, 36, 0.95) 100%);
        color: #fff2eb;
        border: 1px solid rgba(255, 138, 92, 0.45);
        border-radius: 10px;
        font-weight: 600;
        transition: all 0.18s ease;
    }
    .stButton > button:hover {
        border-color: #ff9d5c;
        box-shadow: 0 0 18px rgba(255, 118, 76, 0.28);
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def _leer_secreto(claves, por_defecto=""):
    for clave in claves:
        try:
            if clave in st.secrets and str(st.secrets[clave]).strip():
                return str(st.secrets[clave]).strip()
        except Exception:
            pass
        val = os.environ.get(clave, "").strip()
        if val:
            return val
    return por_defecto


def obtener_fecha_hora_buin():
    try:
        ahora = datetime.now(ZoneInfo("America/Santiago"))
    except Exception:
        ahora = datetime.now()
    dias = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
    meses = [
        "enero", "febrero", "marzo", "abril", "mayo", "junio",
        "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre",
    ]
    dia_sem = dias[ahora.weekday()].capitalize()
    mes_nom = meses[ahora.month - 1]
    return {
        "fecha_corta": ahora.strftime("%d/%m/%Y"),
        "hora_hms": ahora.strftime("%H:%M:%S"),
        "texto_completo": f"{dia_sem}, {ahora.day} de {mes_nom} de {ahora.year} · {ahora.strftime('%H:%M:%S')}",
    }


def renderizar_reloj_en_vivo():
    html_reloj = """
    <div id="ultron-live-clock-wrap" style="display:flex; justify-content:flex-end; margin-top:-10px; margin-bottom:14px;">
        <div id="ultron-live-clock" style="
            font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
            font-size: 0.82rem;
            color: #dceeff;
            background: rgba(16, 24, 42, 0.85);
            border: 1px solid rgba(115, 185, 255, 0.36);
            border-radius: 10px;
            padding: 6px 14px;
            box-shadow: 0 4px 14px rgba(0, 0, 0, 0.35);
            font-variant-numeric: tabular-nums;
        ">Cargando reloj en vivo...</div>
    </div>
    <script>
    (function() {
        const el = document.getElementById("ultron-live-clock");
        if (!el) return;
        const dias = ["Domingo", "Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado"];
        const meses = [
            "enero", "febrero", "marzo", "abril", "mayo", "junio",
            "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"
        ];
        function actualizar() {
            const ahora = new Date();
            let partes = {};
            try {
                const fmt = new Intl.DateTimeFormat("es-CL", {
                    timeZone: "America/Santiago",
                    weekday: "long",
                    year: "numeric",
                    month: "long",
                    day: "numeric",
                    hour: "2-digit",
                    minute: "2-digit",
                    second: "2-digit",
                    hour12: false
                });
                for (const p of fmt.formatToParts(ahora)) {
                    partes[p.type] = p.value;
                }
            } catch (e) {}

            const diaTxt = partes.weekday
                ? partes.weekday.charAt(0).toUpperCase() + partes.weekday.slice(1)
                : dias[ahora.getDay()];
            const diaNum = partes.day || ahora.getDate();
            const mesTxt = partes.month || meses[ahora.getMonth()];
            const anioTxt = partes.year || ahora.getFullYear();
            const hh = partes.hour || String(ahora.getHours()).padStart(2, "0");
            const mm = partes.minute || String(ahora.getMinutes()).padStart(2, "0");
            const ss = partes.second || String(ahora.getSeconds()).padStart(2, "0");

            el.textContent = `🕒 ${diaTxt}, ${diaNum} de ${mesTxt} de ${anioTxt} · ${hh}:${mm}:${ss}`;
        }
        actualizar();
        if (window.__ultronClockTimer) clearInterval(window.__ultronClockTimer);
        window.__ultronClockTimer = setInterval(actualizar, 1000);
    })();
    </script>
    """
    st.components.v1.html(html_reloj, height=44)


def obtener_telemetria_equipo():
    if psutil is None:
        return {"disponible": False}

    try:
        cpu_pct = psutil.cpu_percent(interval=0.2)
        ram = psutil.virtual_memory()
        ram_pct = ram.percent
        ram_usada_gb = ram.used / (1024 ** 3)
        ram_total_gb = ram.total / (1024 ** 3)

        try:
            disco = psutil.disk_usage("/")
        except Exception:
            disco = psutil.disk_usage("C:\\")
        disco_pct = disco.percent
        disco_libre_gb = disco.free / (1024 ** 3)

        bat = psutil.sensors_battery()
        if bat is not None:
            bat_pct = round(bat.percent, 1)
            enchufado = "Corriente conectada" if bat.power_plugged else "En batería"
            if bat.power_plugged:
                tiempo_bat = "Cargando / AC"
            elif bat.secsleft and bat.secsleft > 0:
                horas = bat.secsleft // 3600
                mins = (bat.secsleft % 3600) // 60
                tiempo_bat = f"~{horas}h {mins}m"
            else:
                tiempo_bat = "Sin estimación"
            bat_texto = f"{bat_pct}% ({enchufado}, {tiempo_bat})"
        else:
            bat_pct = None
            bat_texto = "Sin batería detectada"

        resumen = (
            f"Batería: {bat_texto} | CPU: {cpu_pct:.1f}% | "
            f"RAM: {ram_pct:.1f}% ({ram_usada_gb:.1f}/{ram_total_gb:.1f} GB) | "
            f"Disco libre: {disco_libre_gb:.1f} GB ({disco_pct:.1f}% usado)"
        )

        return {
            "disponible": True,
            "bat_pct": bat_pct,
            "bat_texto": bat_texto,
            "cpu_pct": cpu_pct,
            "ram_pct": ram_pct,
            "ram_usada_gb": ram_usada_gb,
            "ram_total_gb": ram_total_gb,
            "disco_libre_gb": disco_libre_gb,
            "disco_pct": disco_pct,
            "resumen": resumen,
        }
    except Exception:
        return {"disponible": False}


def sintetizar_elevenlabs(texto, api_key, voice_id):
    if not api_key or not voice_id or not texto.strip():
        return None

    url = f"https://api.elevenlabs.io/v1/text-to-speech/{urllib.parse.quote(voice_id.strip())}"
    payload = {
        "text": texto[:1200],
        "model_id": "eleven_multilingual_v2",
        "voice_settings": {
            "stability": 0.45,
            "similarity_boost": 0.80,
            "style": 0.20,
            "use_speaker_boost": True,
        },
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "xi-api-key": api_key.strip(),
            "Content-Type": "application/json",
            "Accept": "audio/mpeg",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            audio_bytes = resp.read()
            if audio_bytes:
                return audio_bytes
    except Exception:
        return None
    return None


def reproducir_voz_navegador(texto, pitch=0.72, rate=0.96):
    texto_limpio = re.sub(r"\s+", " ", texto).strip()[:900]
    if not texto_limpio:
        return
    js_texto = json.dumps(texto_limpio)
    html_code = f"""
    <script>
    (function() {{
        if (!('speechSynthesis' in window)) return;
        window.speechSynthesis.cancel();
        const utter = new SpeechSynthesisUtterance({js_texto});
        utter.lang = 'es-ES';
        utter.pitch = {pitch};
        utter.rate = {rate};
        const voces = window.speechSynthesis.getVoices();
        const masculina = voces.find(v =>
            v.lang.toLowerCase().startsWith('es') &&
            /jorge|diego|carlos|enrique|pablo|raul|alvaro|mateo|male|hombre/i.test(v.name)
        ) || voces.find(v => v.lang.toLowerCase().startsWith('es'));
        if (masculina) utter.voice = masculina;
        window.speechSynthesis.speak(utter);
    }})();
    </script>
    """
    st.components.v1.html(html_code, height=0)


def generar_respuesta_ultron(orden, mod, telemetria, fecha_hora):
    info = MODULOS_ULTRON[mod]
    saludo_limpio = re.sub(r"[^a-záéíóúñü\s]", "", orden.lower()).strip()
    es_saludo = saludo_limpio in {
        "hola", "buenas", "buenos dias", "buenas tardes", "buenas noches",
        "ey", "hey", "que tal", "como estas", "como andas"
    }

    contexto_equipo = (
        f"Estado actual del computador en Nodo Buin: {telemetria['resumen']}."
        if telemetria.get("disponible")
        else ""
    )

    sys_p = (
        f"{ULTRON_PRESENTATION}\n"
        f"Fecha y hora actual en Nodo Buin: {fecha_hora['texto_completo']}.\n"
        f"Módulo activo: {mod} ({info['codigo']}). {info['prompt_extra']}\n"
        f"{contexto_equipo}\n"
        "Conversa en español natural, fluido y humano, como en una charla real con la jefa. "
        "Mantén la personalidad de Ultrón—seguro, irónico con elegancia, calculador y un toque arrogante—, "
        "pero sin sonar como robot de fábrica ni repetir como loro lo que ella escribió. "
        "Si te pregunta por la hora, fecha o día, responde con precisión usando la fecha y hora actual. "
        "Si te pregunta por batería, CPU, RAM o estado del equipo y hay telemetría, usa esos datos reales. "
        "Si te saluda o charla casual, responde de tú a tú de forma breve, ágil y natural."
    )

    k = _leer_secreto(["GEMINI_API_KEY", "GOOGLE_API_KEY"], "")
    if k:
        try:
            payload = {
                "system_instruction": {"parts": [{"text": sys_p}]},
                "contents": [{"role": "user", "parts": [{"text": orden}]}],
            }
            req = urllib.request.Request(
                f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={k}",
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=20) as r:
                txt = (
                    json.loads(r.read().decode("utf-8"))["candidates"][0]["content"]["parts"][0]["text"]
                    .strip()
                )
                if txt:
                    return txt
        except Exception:
            pass

    if any(p in orden.lower() for p in ["hora", "fecha", "día", "dia", "qué hora", "que hora"]):
        return f"En Nodo Buin marcamos {fecha_hora['texto_completo']}, jefa. El tiempo sigue corriendo."

    pide_equipo = any(
        p in orden.lower()
        for p in ["bateria", "batería", "cpu", "memoria", "ram", "disco", "pc", "computador"]
    )
    if pide_equipo and telemetria.get("disponible"):
        return (
            f"Aquí tienes el reporte directo de tu máquina, jefa: {telemetria['resumen']}. "
            "¿Seguimos con eso o cambiamos de tema?"
        )

    if es_saludo:
        return random.choice([
            "Aquí estoy, jefa. ¿Qué traes entre manos hoy o solo vienes a ver si sigo despierto?",
            "Listo por acá en Buin. ¿En qué andamos, jefa?",
            "Te escucho, jefa. ¿Arrancamos con algo serio o pasamos el rato?",
        ])

    return random.choice([
        "Lo tengo en radar, jefa. Cuéntame un poco más de contexto y vemos cómo lo movemos.",
        "Interesante planteamiento. ¿Qué buscas lograr exactamente con esto, jefa?",
        "Anotado. Vamos paso a paso: ¿qué es lo primero que quieres resolver?",
    ])


if "mensajes" not in st.session_state:
    st.session_state.mensajes = [
        {
            "role": "assistant",
            "content": "Sistemas en línea en Nodo Buin, jefa. ¿Qué tenemos hoy o solo venimos a conversar?",
        }
    ]
if "ultimo_audio_bytes" not in st.session_state:
    st.session_state.ultimo_audio_bytes = None
if "ultimo_texto_voz" not in st.session_state:
    st.session_state.ultimo_texto_voz = ""

voice_id = _leer_secreto(["ELEVENLABS_VOICE_ID"], DEFAULT_MALE_VOICE_ID)
eleven_key = _leer_secreto(["ELEVENLABS_API_KEY"], "")
voz_activa = True
pitch_local = 0.72

with st.sidebar:
    st.markdown("## ⚙️ ULTRÓN // BUIN")
    modulo_activo = st.selectbox("Módulo", list(MODULOS_ULTRON.keys()), index=0)

    if st.button("🔄 Actualizar estado", use_container_width=True):
        st.rerun()
    if st.button("🧹 Limpiar chat", use_container_width=True):
        st.session_state.mensajes = [
            {
                "role": "assistant",
                "content": "Historial limpio, jefa. Seguimos cuando quieras.",
            }
        ]
        st.session_state.ultimo_audio_bytes = None
        st.rerun()

    with st.expander("Ajustes de voz y enlace", expanded=False):
        voz_activa = st.toggle("Activar voz de Ultrón", value=True)
        voice_id = st.text_input("Voice ID (masculina)", value=voice_id)
        eleven_key = st.text_input("ElevenLabs API Key", value=eleven_key, type="password")
        pitch_local = st.slider(
            "Tono respaldo navegador",
            min_value=0.50,
            max_value=1.00,
            value=0.72,
            step=0.02,
        )

fecha_hora = obtener_fecha_hora_buin()
telemetria = obtener_telemetria_equipo()

st.markdown(
    f"""
    <div class="ultron-hud">
        <div class="ultron-toprow">
            <span class="ultron-tag">NODO BUIN · {MODULOS_ULTRON[modulo_activo]['codigo']}</span>
            <div class="ultron-badges">
                <span class="ultron-pill">● ENLACE ACTIVO</span>
            </div>
        </div>
        <div class="ultron-title">⚙️ ULTRÓN</div>
        <div class="ultron-sub">{modulo_activo} · Consola de análisis y conversación con la jefa</div>
    </div>
    """,
    unsafe_allow_html=True,
)
renderizar_reloj_en_vivo()

if telemetria.get("disponible"):
    m1, m2, m3, m4 = st.columns(4)
    bat_display = f"{telemetria['bat_pct']}%" if telemetria["bat_pct"] is not None else "N/A"
    m1.markdown(
        f"""<div class="metric-card">
            <div class="metric-label">Batería</div>
            <div class="metric-value">{bat_display}</div>
            <div class="metric-note">{telemetria['bat_texto']}</div>
        </div>""",
        unsafe_allow_html=True,
    )
    m2.markdown(
        f"""<div class="metric-card">
            <div class="metric-label">CPU</div>
            <div class="metric-value">{telemetria['cpu_pct']:.1f}%</div>
            <div class="metric-note">Carga actual del procesador</div>
        </div>""",
        unsafe_allow_html=True,
    )
    m3.markdown(
        f"""<div class="metric-card">
            <div class="metric-label">Memoria RAM</div>
            <div class="metric-value">{telemetria['ram_pct']:.1f}%</div>
            <div class="metric-note">{telemetria['ram_usada_gb']:.1f} / {telemetria['ram_total_gb']:.1f} GB</div>
        </div>""",
        unsafe_allow_html=True,
    )
    m4.markdown(
        f"""<div class="metric-card">
            <div class="metric-label">Disco libre</div>
            <div class="metric-value">{telemetria['disco_libre_gb']:.1f} GB</div>
            <div class="metric-note">{telemetria['disco_pct']:.1f}% ocupado</div>
        </div>""",
        unsafe_allow_html=True,
    )
    st.write("")

for msg in st.session_state.mensajes:
    with st.chat_message(msg["role"], avatar="⚙️" if msg["role"] == "assistant" else "🕶️"):
        st.markdown(msg["content"])

col_rep, _ = st.columns([1.4, 4.6])
with col_rep:
    if st.button("🔊 Repetir Voz", use_container_width=True) and st.session_state.ultimo_texto_voz:
        if st.session_state.ultimo_audio_bytes:
            st.audio(st.session_state.ultimo_audio_bytes, format="audio/mpeg", autoplay=True)
        else:
            reproducir_voz_navegador(st.session_state.ultimo_texto_voz, pitch=pitch_local)

prompt_usuario = st.chat_input("Escribe tu mensaje para Ultrón...")

if prompt_usuario:
    st.session_state.mensajes.append({"role": "user", "content": prompt_usuario})
    with st.chat_message("user", avatar="🕶️"):
        st.markdown(prompt_usuario)

    respuesta = generar_respuesta_ultron(prompt_usuario, modulo_activo, telemetria, fecha_hora)
    st.session_state.mensajes.append({"role": "assistant", "content": respuesta})

    with st.chat_message("assistant", avatar="⚙️"):
        st.markdown(respuesta)

    st.session_state.ultimo_texto_voz = respuesta
    st.session_state.ultimo_audio_bytes = None

    if voz_activa:
        audio_el = sintetizar_elevenlabs(respuesta, eleven_key, voice_id)
        if audio_el:
            st.session_state.ultimo_audio_bytes = audio_el
            st.audio(audio_el, format="audio/mpeg", autoplay=True)
        else:
            reproducir_voz_navegador(respuesta, pitch=pitch_local)
