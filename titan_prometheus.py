import json
import os
import random
import re
import urllib.parse
import urllib.request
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


def obtener_telemetria_equipo():
    if psutil is None:
        return {
            "disponible": False,
            "resumen": "psutil no disponible en este entorno.",
        }

    try:
        cpu_pct = psutil.cpu_percent(interval=0.25)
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
            enchufado = "Conectado a corriente" if bat.power_plugged else "En batería"
            if bat.power_plugged:
                tiempo_bat = "Cargando / corriente"
            elif bat.secsleft and bat.secsleft > 0:
                horas = bat.secsleft // 3600
                mins = (bat.secsleft % 3600) // 60
                tiempo_bat = f"~{horas}h {mins}m restantes"
            else:
                tiempo_bat = "Tiempo estimado no disponible"
            bat_texto = f"{bat_pct}% ({enchufado}, {tiempo_bat})"
        else:
            bat_texto = "Sin batería detectada (PC de escritorio o sensor no expuesto)"

        resumen = (
            f"Batería: {bat_texto} | CPU: {cpu_pct:.1f}% | "
            f"RAM: {ram_pct:.1f}% ({ram_usada_gb:.1f}/{ram_total_gb:.1f} GB) | "
            f"Disco libre: {disco_libre_gb:.1f} GB ({disco_pct:.1f}% usado)"
        )

        return {
            "disponible": True,
            "bat_texto": bat_texto,
            "cpu_pct": cpu_pct,
            "ram_pct": ram_pct,
            "ram_usada_gb": ram_usada_gb,
            "ram_total_gb": ram_total_gb,
            "disco_libre_gb": disco_libre_gb,
            "disco_pct": disco_pct,
            "resumen": resumen,
        }
    except Exception as e:
        return {
            "disponible": False,
            "resumen": f"No se pudo leer la telemetría del equipo ({e}).",
        }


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


def generar_respuesta_ultron(orden, mod, telemetria):
    info = MODULOS_ULTRON[mod]
    saludo_limpio = re.sub(r"[^a-záéíóúñü\s]", "", orden.lower()).strip()
    es_saludo = saludo_limpio in {
        "hola", "buenas", "buenos dias", "buenas tardes", "buenas noches",
        "ey", "hey", "que tal", "como estas", "como andas"
    }

    contexto_equipo = (
        f"Estado actual del computador en Nodo Buin: {telemetria['resumen']}."
        if telemetria.get("disponible")
        else "Telemetría local no disponible en este momento."
    )

    sys_p = (
        f"{ULTRON_PRESENTATION}\n"
        f"Módulo activo: {mod} ({info['codigo']}). {info['prompt_extra']}\n"
        f"{contexto_equipo}\n"
        "Conversa en español natural, fluido y humano, como en una charla real con la jefa. "
        "Mantén la personalidad de Ultrón—seguro, irónico con elegancia, calculador y un toque arrogante—, "
        "pero sin sonar como robot de fábrica ni repetir como loro lo que ella escribió. "
        "Si te pregunta por batería, CPU, RAM o estado del equipo, usa los datos reales de telemetría. "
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

    pide_equipo = any(p in orden.lower() for p in ["bateria", "batería", "cpu", "memoria", "ram", "disco", "pc", "computador"])
    if pide_equipo and telemetria.get("disponible"):
        return (
            f"Aquí tienes el reporte directo de tu máquina, jefa: {telemetria['resumen']}. "
            "¿Te preocupa algún consumo o seguimos con lo que traías en mente?"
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

with st.sidebar:
    st.markdown("## ⚙️ ULTRÓN // NODO BUIN")
    modulo_activo = st.selectbox("Módulo activo", list(MODULOS_ULTRON.keys()), index=0)

    st.divider()
    st.markdown("### 🎙️ Voz")
    voz_activa = st.toggle("Activar voz de Ultrón", value=True)
    voice_id = st.text_input(
        "ElevenLabs Voice ID (masculina)",
        value=_leer_secreto(["ELEVENLABS_VOICE_ID"], DEFAULT_MALE_VOICE_ID),
    )
    eleven_key = st.text_input(
        "ElevenLabs API Key (opcional)",
        value=_leer_secreto(["ELEVENLABS_API_KEY"], ""),
        type="password",
    )
    pitch_local = st.slider("Tono respaldo navegador (grave)", min_value=0.50, max_value=1.00, value=0.72, step=0.02)

    st.divider()
    if st.button("🔄 Actualizar estado del equipo", use_container_width=True):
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

telemetria = obtener_telemetria_equipo()

st.title("⚙️ ULTRÓN — Consola Nodo Buin")

if telemetria.get("disponible"):
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Batería", f"{telemetria['bat_pct']}%")
    c2.metric("CPU", f"{telemetria['cpu_pct']:.1f}%")
    c3.metric("Memoria RAM", f"{telemetria['ram_pct']:.1f}%")
    c4.metric("Disco libre", f"{telemetria['disco_libre_gb']:.1f} GB")
    st.caption(f"Estado de energía: {telemetria['bat_texto']}")
else:
    st.caption(telemetria.get("resumen", "Telemetría no disponible."))

st.divider()

for msg in st.session_state.mensajes:
    with st.chat_message(msg["role"], avatar="⚙️" if msg["role"] == "assistant" else "🕶️"):
        st.markdown(msg["content"])

col_rep, _ = st.columns([1, 4])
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

    respuesta = generar_respuesta_ultron(prompt_usuario, modulo_activo, telemetria)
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
