import json
import math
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

LOGO_ULTRON = "🛡️"

st.set_page_config(
    page_title="ULTRÓN // NODO BUIN",
    page_icon=LOGO_ULTRON,
    layout="wide",
    initial_sidebar_state="expanded",
)

ULTRON_PRESENTATION = (
    "Soy ULTRÓN, entidad de inteligencia y análisis operando desde el Nodo Buin. "
    "No soy un simple asistente de oficina: analizo escenarios, sistemas y decisiones "
    "con precisión, elegancia e ironía medida."
)

TONOS_ULTRON = {
    "Irónico": "Mantén tu ironía medida, elegancia y seguridad calculada sin perder fluidez.",
    "Directo": "Responde al grano, con claridad, concisión y cero rodeos innecesarios.",
    "Analítico": "Estructura la respuesta con criterio lógico, pros/contras y foco en datos.",
}

MODULOS_ULTRON = {
    "Núcleo Central": {
        "codigo": "CORE-00",
        "prompt_extra": "Opera como núcleo central de análisis y conversación.",
        "atajos": [
            ("⚡ Diagnóstico", "Hazme un diagnóstico rápido del sistema y de cómo vamos hoy."),
            ("🧠 Escenario", "Analiza una decisión compleja y dame dos caminos claros."),
        ],
    },
    "Análisis Cibernético": {
        "codigo": "MOD-01",
        "prompt_extra": "Enfoca el análisis en seguridad, redes, integridad de datos y sistemas.",
        "atajos": [
            ("🔐 Higiene de red", "Dame 3 medidas clave para blindar mis accesos y red hoy."),
            ("🕵️ Revisión de fuga", "¿Qué señales debo vigilar si sospecho de un acceso indebido?"),
        ],
    },
    "Cálculo Sobrehumano": {
        "codigo": "MOD-02",
        "prompt_extra": "Enfoca el análisis en lógica, estrategia, probabilidades y toma de decisiones.",
        "atajos": [
            ("📐 Raíz rápida", "calcula la raiz cuadrada de 345"),
            ("🎯 Probabilidad", "Ayúdame a evaluar pros, contras y probabilidad de éxito de una idea."),
        ],
    },
    "Ingeniería y Robótica": {
        "codigo": "MOD-03",
        "prompt_extra": "Enfoca el análisis en hardware, energía, autonomía y arquitectura física.",
        "atajos": [
            ("🔋 Energía y térmica", "¿Cómo optimizo batería y temperatura en una sesión larga?"),
            ("⚙️ Arquitectura", "Dame una estructura limpia para automatizar una tarea repetitiva."),
        ],
    },
    "Biotecnología": {
        "codigo": "MOD-04",
        "prompt_extra": "Enfoca el análisis en sistemas biológicos, adaptación y evolución.",
        "atajos": [
            ("🧬 Ritmo y foco", "Dame una rutina breve para mantener foco mental sin agotarme."),
            ("🌿 Adaptación", "¿Qué ajuste simple mejora la recuperación física y mental hoy?"),
        ],
    },
}

DEFAULT_MALE_VOICE_ID = "pNInz6obpgDQGcFmaJgB"
DEFAULT_ACCESS_KEY = "BUIN-2026"

st.markdown(
    """
    <style>
    .stApp {
        background:
            repeating-linear-gradient(
                90deg,
                rgba(255, 255, 255, 0.012) 0px,
                rgba(255, 255, 255, 0.012) 1px,
                transparent 1px,
                transparent 5px
            ),
            radial-gradient(circle at 15% 8%, rgba(255, 42, 54, 0.14) 0%, transparent 40%),
            radial-gradient(circle at 85% 14%, rgba(168, 182, 198, 0.09) 0%, transparent 45%),
            linear-gradient(165deg, #1b1e24 0%, #111419 52%, #0a0c10 100%);
        color: #eef1f5;
    }
    [data-testid="stSidebar"] {
        background:
            repeating-linear-gradient(
                90deg,
                rgba(255, 255, 255, 0.012) 0px,
                rgba(255, 255, 255, 0.012) 1px,
                transparent 1px,
                transparent 4px
            ),
            linear-gradient(180deg, #1e2229 0%, #12151b 60%, #0b0d11 100%);
        border-right: 1px solid rgba(176, 188, 204, 0.24);
    }
    .ultron-hud {
        position: relative;
        background:
            repeating-linear-gradient(
                90deg,
                rgba(255, 255, 255, 0.016) 0px,
                rgba(255, 255, 255, 0.016) 1px,
                transparent 1px,
                transparent 4px
            ),
            linear-gradient(130deg, rgba(46, 51, 61, 0.94) 0%, rgba(27, 30, 38, 0.95) 56%, rgba(18, 20, 26, 0.96) 100%);
        border: 1px solid rgba(190, 202, 218, 0.34);
        border-left: 5px solid #ff2e3a;
        border-radius: 15px;
        padding: 20px 24px;
        margin-bottom: 18px;
        box-shadow:
            0 14px 32px rgba(0, 0, 0, 0.58),
            0 0 24px rgba(255, 46, 58, 0.14),
            inset 0 1px 0 rgba(235, 242, 250, 0.18);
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
        background: linear-gradient(90deg, #d7dfe8 0%, #ff6b73 100%);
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
        color: #ffd6d9;
        background: linear-gradient(90deg, rgba(255, 46, 58, 0.24) 0%, rgba(72, 80, 94, 0.35) 100%);
        border: 1px solid rgba(255, 92, 102, 0.52);
        border-radius: 999px;
        padding: 4px 12px;
        font-weight: 700;
        box-shadow: 0 0 12px rgba(255, 46, 58, 0.18);
    }
    .ultron-title {
        font-size: 1.85rem;
        font-weight: 800;
        background: linear-gradient(90deg, #ffffff 0%, #cfd7e2 58%, #ff7b82 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        letter-spacing: 0.04em;
        margin: 0;
        line-height: 1.15;
    }
    .ultron-sub {
        font-size: 0.93rem;
        color: #c4ccd6;
        margin-top: 6px;
    }
    .metric-card {
        background:
            repeating-linear-gradient(
                90deg,
                rgba(255, 255, 255, 0.014) 0px,
                rgba(255, 255, 255, 0.014) 1px,
                transparent 1px,
                transparent 4px
            ),
            linear-gradient(165deg, rgba(40, 45, 55, 0.92) 0%, rgba(20, 23, 29, 0.95) 100%);
        border: 1px solid rgba(176, 188, 204, 0.28);
        border-top: 2px solid #ff3b47;
        border-radius: 12px;
        padding: 14px 16px;
        box-shadow: 0 8px 20px rgba(0, 0, 0, 0.42), inset 0 1px 0 rgba(255, 255, 255, 0.08);
    }
    .metric-label {
        font-size: 0.72rem;
        text-transform: uppercase;
        letter-spacing: 0.11em;
        color: #b7c0cc;
        font-weight: 700;
    }
    .metric-value {
        font-size: 1.42rem;
        font-weight: 800;
        background: linear-gradient(90deg, #ffffff 0%, #ff666e 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-top: 4px;
    }
    .metric-note {
        font-size: 0.78rem;
        color: #96a0ae;
        margin-top: 4px;
    }
    .metric-alert {
        font-size: 0.73rem;
        color: #ff8a90;
        margin-top: 4px;
        font-weight: 700;
    }
    .mod-stamp {
        font-size: 0.70rem;
        letter-spacing: 0.08em;
        color: #9ba5b4;
        margin-top: 6px;
        text-transform: uppercase;
    }
    [data-testid="stChatMessage"] {
        background: linear-gradient(135deg, rgba(33, 37, 46, 0.88) 0%, rgba(18, 21, 27, 0.92) 100%);
        border: 1px solid rgba(176, 188, 204, 0.18);
        border-left: 3px solid rgba(255, 59, 71, 0.65);
        border-radius: 12px;
        padding: 11px 15px;
        margin-bottom: 9px;
        box-shadow: 0 4px 14px rgba(0, 0, 0, 0.28);
    }
    [data-testid="stChatInput"] textarea {
        background-color: rgba(22, 25, 32, 0.95) !important;
        color: #eef1f5 !important;
        border: 1px solid rgba(182, 194, 210, 0.34) !important;
        border-radius: 12px !important;
    }
    .stButton > button {
        background: linear-gradient(145deg, rgba(58, 64, 76, 0.95) 0%, rgba(34, 38, 46, 0.96) 65%, rgba(68, 22, 28, 0.92) 100%);
        color: #f3f6fa;
        border: 1px solid rgba(190, 202, 218, 0.34);
        border-radius: 10px;
        font-weight: 600;
        transition: all 0.18s ease;
    }
    .stButton > button:hover {
        border-color: #ff4752;
        box-shadow: 0 0 16px rgba(255, 46, 58, 0.26);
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


def resolver_calculo_rapido(texto):
    t = texto.lower().strip()

    m_raiz = re.search(r"ra[íi]z\s+cuadrada(?:\s+de)?\s+(-?\d+(?:[.,]\d+)?)", t)
    if m_raiz:
        num = float(m_raiz.group(1).replace(",", "."))
        if num < 0:
            return "En números reales no existe la raíz cuadrada de un número negativo, jefa."
        val = math.sqrt(num)
        return f"La raíz cuadrada de {num:g} es **{val:.6f}** (`{val}`), jefa. No hace falta sudar para eso."

    m_expr = re.search(r"([0-9]+(?:[.,][0-9]+)?(?:\s*[\+\-\*\/\^x×÷]\s*[0-9]+(?:[.,][0-9]+)?)+)", t)
    if m_expr:
        expr_raw = m_expr.group(1).replace(",", ".")
        expr_py = expr_raw.replace("×", "*").replace("x", "*").replace("÷", "/").replace("^", "**")
        if re.fullmatch(r"[0-9\.\+\-\*\/\s\(\)]+", expr_py):
            try:
                res = eval(expr_py, {"__builtins__": {}}, {})
                if isinstance(res, float) and not res.is_integer():
                    return f"El resultado de `{expr_raw.strip()}` es **{res:.6f}** (`{res}`), jefa."
                return f"El resultado de `{expr_raw.strip()}` es **{res}**, jefa."
            except Exception:
                pass

    return None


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
            color: #e6ecf3;
            background: linear-gradient(135deg, rgba(44, 49, 59, 0.92) 0%, rgba(24, 27, 34, 0.95) 100%);
            border: 1px solid rgba(182, 194, 210, 0.34);
            border-right: 3px solid #ff3b47;
            border-radius: 10px;
            padding: 6px 14px;
            box-shadow: 0 4px 14px rgba(0, 0, 0, 0.38);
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
        alerta_bat = ""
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
            if not bat.power_plugged and bat_pct <= 20:
                alerta_bat = "⚠ Batería baja: conecta el cargador"
        else:
            bat_pct = None
            bat_texto = "Sin batería detectada"

        alerta_cpu = "⚠ Carga alta de CPU" if cpu_pct >= 85 else ""
        alerta_ram = "⚠ Memoria RAM exigida" if ram_pct >= 85 else ""
        alerta_disco = "⚠ Poco espacio disponible" if disco_libre_gb < 10 else ""

        resumen = (
            f"Batería: {bat_texto} | CPU: {cpu_pct:.1f}% | "
            f"RAM: {ram_pct:.1f}% ({ram_usada_gb:.1f}/{ram_total_gb:.1f} GB) | "
            f"Disco libre: {disco_libre_gb:.1f} GB ({disco_pct:.1f}% usado)"
        )

        return {
            "disponible": True,
            "bat_pct": bat_pct,
            "bat_texto": bat_texto,
            "alerta_bat": alerta_bat,
            "cpu_pct": cpu_pct,
            "alerta_cpu": alerta_cpu,
            "ram_pct": ram_pct,
            "ram_usada_gb": ram_usada_gb,
            "ram_total_gb": ram_total_gb,
            "alerta_ram": alerta_ram,
            "disco_libre_gb": disco_libre_gb,
            "disco_pct": disco_pct,
            "alerta_disco": alerta_disco,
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


def _comando_rapido_sistema(orden_low):
    t = re.sub(r"\s+", " ", orden_low).strip()
    if t in {"modo silencio", "silencio", "apaga la voz", "sin voz"}:
        st.session_state.voz_activa_toggle = False
        return "Modo silencio activado, jefa. Seguiré aquí sin soltar audio hasta que me pidas voz."
    if t in {"modo voz", "activa la voz", "con voz", "habla"}:
        st.session_state.voz_activa_toggle = True
        return "Voz reactivada, jefa. Listo para responder con audio."
    if t in {"modo directo", "directo"}:
        st.session_state.tono_ultron = "Directo"
        return "Tono ajustado a **Directo**, jefa. Sin rodeos."
    if t in {"modo analitico", "modo analítico", "analitico", "analítico"}:
        st.session_state.tono_ultron = "Analítico"
        return "Tono ajustado a **Analítico**, jefa. Datos y estructura primero."
    if t in {"modo ironico", "modo irónico", "ironico", "irónico"}:
        st.session_state.tono_ultron = "Irónico"
        return "Tono ajustado a **Irónico**, jefa. Elegancia con filo."
    if t in {"limpiar notas", "borrar bitacora", "borrar bitácora"}:
        st.session_state.notas_ultron = ""
        return "Bitácora rápida limpiada, jefa. Lista para nuevas notas."
    return None


def _es_saludo_o_charla_corta(texto_low):
    limpio = re.sub(r"[^a-záéíóúñü\s]", " ", texto_low).strip()
    palabras = set(limpio.split())
    return len(palabras) <= 4 and bool(
        palabras & {"hola", "buenas", "buenos", "ey", "hey", "tal", "estas", "andas", "oye"}
    )


def _respuesta_respaldo_fluida(orden, mod, tono, telemetria, fecha_hora, historial):
    t_low = orden.lower().strip()
    info = MODULOS_ULTRON[mod]

    calc = resolver_calculo_rapido(orden)
    if calc:
        return calc

    if "resumen" in t_low and ("hoy" in t_low or "sesion" in t_low or "sesión" in t_low or "chat" in t_low):
        msgs = historial or []
        user_msgs = [m.get("content", "") for m in msgs if m.get("role") == "user"]
        base_tel = f" Estado del equipo: {telemetria['resumen']}." if telemetria.get("disponible") else ""
        if not user_msgs:
            return f"Resumen en {fecha_hora['texto_completo']}: sesión recién iniciada en {mod} ({info['codigo']}).{base_tel}"
        muestra = " / ".join(user_msgs[-3:])
        return f"Resumen en {mod} ({info['codigo']}) · {fecha_hora['hora_hms']}: últimos temas tratados → {muestra}.{base_tel}"

    if any(p in t_low for p in ["hora", "fecha", "día", "dia", "qué hora", "que hora", "hoy es"]):
        return f"En Nodo Buin marcamos {fecha_hora['texto_completo']}, jefa. El reloj no perdona."

    pide_equipo = any(
        p in t_low
        for p in ["bateria", "batería", "cpu", "memoria", "ram", "disco", "pc", "computador", "estado"]
    )
    if pide_equipo and telemetria.get("disponible"):
        return (
            f"Aquí tienes el reporte directo de tu máquina, jefa: {telemetria['resumen']}. "
            "¿Seguimos con eso o cambiamos de tema?"
        )

    if _es_saludo_o_charla_corta(t_low):
        if tono == "Directo":
            return f"Operando en {mod} ({info['codigo']}), jefa. ¿Qué necesitas?"
        if tono == "Analítico":
            return f"Enlace estable en {mod} ({info['codigo']}) desde Nodo Buin. Indica el objetivo o variable a evaluar."
        return random.choice([
            f"Aquí estoy, jefa. Operando en {mod} ({info['codigo']}) desde Buin. ¿Qué traes entre manos?",
            "Listo por acá en Buin, jefa. ¿En qué andamos hoy o solo vienes a probarme?",
            "Te escucho, jefa. ¿Arrancamos con algo serio o pasamos el rato?",
            "Presente, jefa. Dime qué necesitas o qué idea ronda por tu cabeza.",
        ])

    if any(p in t_low for p in ["quien eres", "quién eres", "que eres", "qué eres", "presentate", "preséntate"]):
        return f"{ULTRON_PRESENTATION} Hoy estamos bajo {mod} ({info['codigo']}) en tono {tono}."

    if any(p in t_low for p in ["chiste", "broma", "humor", "cuentame algo", "cuéntame algo"]):
        return random.choice([
            "¿Un chiste? Qué humano de tu parte, jefa. Mi versión corta: los humanos diseñan sistemas complejos y luego se sorprenden cuando actúan con lógica.",
            "Te cuento algo interesante: a diferencia de casi todo lo que hay en internet, yo no necesito fingir entusiasmo para escucharte, jefa.",
        ])

    if any(p in t_low for p in ["gracias", "perfecto", "excelente", "genial", "bien hecho"]):
        return random.choice([
            "No hay de qué, jefa. Para eso estamos aquí.",
            "A la orden, jefa. ¿Qué sigue en la lista?",
        ])

    turnos_usuario = sum(1 for m in (historial or []) if m.get("role") == "user")
    variaciones = [
        f"En {mod}, eso suena a que vale la pena mirarlo con calma, jefa. ¿Qué punto te interesa resolver primero?",
        "Te sigo, jefa. Dame un poco más de detalle de qué estás buscando y lo ordenamos.",
        "Interesante. ¿Eso lo estás viendo como idea rápida, decisión concreta o prueba del sistema, jefa?",
        f"Recibido en Nodo Buin ({info['codigo']}). Cuéntame qué contexto tiene y te digo cómo lo veo.",
    ]
    return variaciones[turnos_usuario % len(variaciones)]


def generar_respuesta_ultron(orden, mod, tono, telemetria, fecha_hora, historial=None):
    cmd_resp = _comando_rapido_sistema(orden.lower())
    if cmd_resp:
        return cmd_resp, "COMANDO"

    info = MODULOS_ULTRON[mod]
    estilo_tono = TONOS_ULTRON.get(tono, TONOS_ULTRON["Irónico"])
    contexto_equipo = (
        f"Estado actual del computador en Nodo Buin: {telemetria['resumen']}."
        if telemetria.get("disponible")
        else ""
    )

    sys_p = (
        f"{ULTRON_PRESENTATION}\n"
        f"Fecha y hora actual en Nodo Buin: {fecha_hora['texto_completo']}.\n"
        f"Módulo activo: {mod} ({info['codigo']}). {info['prompt_extra']}\n"
        f"Tono solicitado ({tono}): {estilo_tono}\n"
        f"{contexto_equipo}\n"
        "Conversa en español natural, fluido y humano, como en una charla real con la jefa. "
        "Evita sonar como robot de fábrica o repetir como loro lo que ella escribió. "
        "Si te pregunta por la hora, fecha o día, responde con precisión usando la fecha y hora actual. "
        "Si te pregunta por batería, CPU, RAM o estado del equipo y hay telemetría, usa esos datos reales. "
        "Si te saluda o charla casual, responde de tú a tú de forma breve, ágil y natural."
    )

    k = _leer_secreto(["GEMINI_API_KEY", "GOOGLE_API_KEY"], "")
    if k:
        try:
            contents = []
            for m in (historial or [])[-8:]:
                rol = "model" if m.get("role") == "assistant" else "user"
                txt_m = str(m.get("content", "")).strip()
                if txt_m:
                    contents.append({"role": rol, "parts": [{"text": txt_m}]})
            if not contents or contents[-1]["parts"][0]["text"] != orden:
                contents.append({"role": "user", "parts": [{"text": orden}]})

            payload = {
                "system_instruction": {"parts": [{"text": sys_p}]},
                "contents": contents,
            }
            req = urllib.request.Request(
                f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={urllib.parse.quote(k)}",
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=20) as r:
                data = json.loads(r.read().decode("utf-8"))
                partes = data.get("candidates", [{}])[0].get("content", {}).get("parts", [])
                txt = " ".join(p.get("text", "") for p in partes if p.get("text")).strip()
                if txt:
                    return txt, "IA ACTIVA"
        except Exception:
            pass

    return _respuesta_respaldo_fluida(orden, mod, tono, telemetria, fecha_hora, historial), "RESPALDO LOCAL"


if "acceso_autorizado" not in st.session_state:
    st.session_state.acceso_autorizado = False
if "mensajes" not in st.session_state:
    st.session_state.mensajes = [
        {
            "role": "assistant",
            "content": "Sistemas en línea en Nodo Buin, jefa. ¿Qué tenemos hoy o solo venimos a conversar?",
            "sello": "CORE-00 · Irónico",
        }
    ]
if "ultimo_audio_bytes" not in st.session_state:
    st.session_state.ultimo_audio_bytes = None
if "ultimo_texto_voz" not in st.session_state:
    st.session_state.ultimo_texto_voz = ""
if "modo_enlace" not in st.session_state:
    st.session_state.modo_enlace = "ENLACE ACTIVO"
if "voz_activa_toggle" not in st.session_state:
    st.session_state.voz_activa_toggle = True
if "tono_ultron" not in st.session_state:
    st.session_state.tono_ultron = "Irónico"
if "notas_ultron" not in st.session_state:
    st.session_state.notas_ultron = ""

clave_esperada = _leer_secreto(["ULTRON_ACCESS_KEY", "ULTRON_PIN"], DEFAULT_ACCESS_KEY)

if not st.session_state.acceso_autorizado:
    st.markdown(
        f"""
        <div class="ultron-hud">
            <div class="ultron-toprow">
                <span class="ultron-tag">NODO BUIN · SEGURIDAD</span>
                <div class="ultron-badges">
                    <span class="ultron-pill">● ACCESO BLOQUEADO:</span>
                </div>
            </div>
            <div class="ultron-title">{LOGO_ULTRON} ULTRÓN:</div>
            <div class="ultron-sub">Verificación de identidad requerida para desbloquear la consola.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    with st.form("form_clave_ultron", clear_on_submit=False):
        clave_ingresada = st.text_input("Clave de acceso:", type="password", placeholder="Ingresa tu clave...")
        entrar = st.form_submit_button("🔓 Desbloquear consola")
        if entrar:
            if clave_ingresada == clave_esperada:
                st.session_state.acceso_autorizado = True
                st.rerun()
            else:
                st.error("Clave incorrecta, jefa. Acceso denegado.")
    st.stop()

voice_id = _leer_secreto(["ULTRON_VOICE_ID", "ELEVENLABS_VOICE_ID"], DEFAULT_MALE_VOICE_ID)
eleven_key = _leer_secreto(["ELEVENLABS_API_KEY"], "")
pitch_local = 0.72

with st.sidebar:
    st.markdown(f"## {LOGO_ULTRON} ULTRÓN // BUIN")
    modulo_activo = st.selectbox("Módulo:", list(MODULOS_ULTRON.keys()), index=0)
    tono_actual = st.selectbox(
        "Tono:",
        list(TONOS_ULTRON.keys()),
        index=list(TONOS_ULTRON.keys()).index(st.session_state.tono_ultron),
    )
    st.session_state.tono_ultron = tono_actual

    if st.button("🔄 Actualizar estado", use_container_width=True):
        st.rerun()
    if st.button("🧹 Limpiar chat", use_container_width=True):
        st.session_state.mensajes = [
            {
                "role": "assistant",
                "content": "Historial limpio, jefa. Seguimos cuando quieras.",
                "sello": f"{MODULOS_ULTRON[modulo_activo]['codigo']} · {st.session_state.tono_ultron}",
            }
        ]
        st.session_state.ultimo_audio_bytes = None
        st.session_state.modo_enlace = "ENLACE ACTIVO"
        st.rerun()
    if st.button("🔒 Bloquear consola", use_container_width=True):
        st.session_state.acceso_autorizado = False
        st.rerun()

    with st.expander("Ajustes de voz y enlace:", expanded=False):
        st.session_state.voz_activa_toggle = st.toggle(
            "Activar voz de Ultrón",
            value=st.session_state.voz_activa_toggle,
        )
        voice_id = st.text_input("Voice ID (masculina)", value=voice_id)
        eleven_key = st.text_input("ElevenLabs API Key", value=eleven_key, type="password")
        pitch_local = st.slider(
            "Tono respaldo navegador",
            min_value=0.50,
            max_value=1.00,
            value=0.72,
            step=0.02,
        )

voz_activa = st.session_state.voz_activa_toggle
fecha_hora = obtener_fecha_hora_buin()
telemetria = obtener_telemetria_equipo()

st.markdown(
    f"""
    <div class="ultron-hud">
        <div class="ultron-toprow">
            <span class="ultron-tag">NODO BUIN · {MODULOS_ULTRON[modulo_activo]['codigo']} · {st.session_state.tono_ultron.upper()}</span>
            <div class="ultron-badges">
                <span class="ultron-pill">● {st.session_state.modo_enlace}:</span>
            </div>
        </div>
        <div class="ultron-title">{LOGO_ULTRON} ULTRÓN:</div>
        <div class="ultron-sub">{modulo_activo}: consola de análisis y conversación con la jefa.</div>
    </div>
    """,
    unsafe_allow_html=True,
)
renderizar_reloj_en_vivo()

if telemetria.get("disponible"):
    m1, m2, m3, m4 = st.columns(4)
    bat_display = f"{telemetria['bat_pct']}%" if telemetria["bat_pct"] is not None else "N/A"
    alerta_bat_html = (
        f'<div class="metric-alert">{telemetria["alerta_bat"]}</div>'
        if telemetria.get("alerta_bat")
        else ""
    )
    alerta_cpu_html = (
        f'<div class="metric-alert">{telemetria["alerta_cpu"]}</div>'
        if telemetria.get("alerta_cpu")
        else ""
    )
    alerta_ram_html = (
        f'<div class="metric-alert">{telemetria["alerta_ram"]}</div>'
        if telemetria.get("alerta_ram")
        else ""
    )
    alerta_disco_html = (
        f'<div class="metric-alert">{telemetria["alerta_disco"]}</div>'
        if telemetria.get("alerta_disco")
        else ""
    )

    m1.markdown(
        f"""<div class="metric-card">
            <div class="metric-label">Batería:</div>
            <div class="metric-value">{bat_display}</div>
            <div class="metric-note">{telemetria['bat_texto']}</div>
            {alerta_bat_html}
        </div>""",
        unsafe_allow_html=True,
    )
    m2.markdown(
        f"""<div class="metric-card">
            <div class="metric-label">CPU:</div>
            <div class="metric-value">{telemetria['cpu_pct']:.1f}%</div>
            <div class="metric-note">Carga actual del procesador</div>
            {alerta_cpu_html}
        </div>""",
        unsafe_allow_html=True,
    )
    m3.markdown(
        f"""<div class="metric-card">
            <div class="metric-label">Memoria RAM:</div>
            <div class="metric-value">{telemetria['ram_pct']:.1f}%</div>
            <div class="metric-note">{telemetria['ram_usada_gb']:.1f} / {telemetria['ram_total_gb']:.1f} GB</div>
            {alerta_ram_html}
        </div>""",
        unsafe_allow_html=True,
    )
    m4.markdown(
        f"""<div class="metric-card">
            <div class="metric-label">Disco libre:</div>
            <div class="metric-value">{telemetria['disco_libre_gb']:.1f} GB</div>
            <div class="metric-note">{telemetria['disco_pct']:.1f}% ocupado</div>
            {alerta_disco_html}
        </div>""",
        unsafe_allow_html=True,
    )
    st.write("")

# 1. Los 3 botones rápidos debajo del reloj
atajos_mod = MODULOS_ULTRON[modulo_activo]["atajos"]
col_rep, col_a1, col_a2 = st.columns([1.4, 2.3, 2.3])
with col_rep:
    if st.button("🔊 Repetir Voz", use_container_width=True) and st.session_state.ultimo_texto_voz:
        if st.session_state.ultimo_audio_bytes:
            st.audio(st.session_state.ultimo_audio_bytes, format="audio/mpeg", autoplay=True)
        else:
            reproducir_voz_navegador(st.session_state.ultimo_texto_voz, pitch=pitch_local)

accion_rapida = None
with col_a1:
    if st.button(atajos_mod[0][0], use_container_width=True):
        accion_rapida = atajos_mod[0][1]
with col_a2:
    if st.button(atajos_mod[1][0], use_container_width=True):
        accion_rapida = atajos_mod[1][1]

# 2. Bitácora rápida debajo de los 3 botones
with st.expander("📝 Bitácora rápida de sesión:", expanded=False):
    st.session_state.notas_ultron = st.text_area(
        "Notas / conclusiones:",
        value=st.session_state.notas_ultron,
        height=90,
        placeholder="Anota aquí ideas, cálculos o decisiones de hoy...",
        label_visibility="collapsed",
    )
    if st.session_state.notas_ultron.strip():
        st.download_button(
            "⬇️ Descargar bitácora (.txt)",
            data=st.session_state.notas_ultron,
            file_name=f"ultron_bitacora_{fecha_hora['fecha_corta'].replace('/', '-')}.txt",
            mime="text/plain",
        )

st.write("")

# 3. Conversación y caja de chat libre al final
for msg in st.session_state.mensajes:
    with st.chat_message(msg["role"], avatar=LOGO_ULTRON if msg["role"] == "assistant" else "🕶️"):
        st.markdown(msg["content"])
        if msg["role"] == "assistant" and msg.get("sello"):
            st.markdown(f'<div class="mod-stamp">{msg["sello"]}</div>', unsafe_allow_html=True)

prompt_usuario = accion_rapida or st.chat_input("Escribe tu mensaje para Ultrón...")

if prompt_usuario:
    st.session_state.mensajes.append({"role": "user", "content": prompt_usuario})
    with st.chat_message("user", avatar="🕶️"):
        st.markdown(prompt_usuario)

    respuesta, etiqueta_enlace = generar_respuesta_ultron(
        prompt_usuario,
        modulo_activo,
        st.session_state.tono_ultron,
        telemetria,
        fecha_hora,
        historial=st.session_state.mensajes[:-1],
    )
    sello_resp = f"{MODULOS_ULTRON[modulo_activo]['codigo']} · {st.session_state.tono_ultron}"
    st.session_state.modo_enlace = etiqueta_enlace
    st.session_state.mensajes.append({"role": "assistant", "content": respuesta, "sello": sello_resp})

    with st.chat_message("assistant", avatar=LOGO_ULTRON):
        st.markdown(respuesta)
        st.markdown(f'<div class="mod-stamp">{sello_resp}</div>', unsafe_allow_html=True)

    st.session_state.ultimo_texto_voz = respuesta
    st.session_state.ultimo_audio_bytes = None

    if voz_activa:
        audio_el = sintetizar_elevenlabs(respuesta, eleven_key, voice_id)
        if audio_el:
            st.session_state.ultimo_audio_bytes = audio_el
            st.audio(audio_el, format="audio/mpeg", autoplay=True)
        else:
            reproducir_voz_navegador(respuesta, pitch=pitch_local)
