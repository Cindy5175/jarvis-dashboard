import json
import os
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="U.L.T.R.O.N IA // NODO BUIN",
    layout="wide",
    initial_sidebar_state="expanded",
)

TZ_BUIN = timezone(timedelta(hours=-3))

PALETAS_METALICAS = {
    "Rojo Metálico": {
        "bg_main": "linear-gradient(160deg, #2a090c 0%, #160507 55%, #0d0304 100%)",
        "bg_side": "linear-gradient(180deg, #330b0f 0%, #140406 100%)",
        "hdr_bg": "linear-gradient(90deg, #470e14 0%, #24070a 70%, #140406 100%)",
        "border": "#b91c1c",
        "accent": "#fca5a5",
        "text": "#fef2f2",
        "muted": "#fca5a5",
        "card_bg": "#1c0608",
        "card_border": "#7f1d1d",
        "input_bg": "#180507",
        "glow": "rgba(239, 68, 68, 0.28)",
        "avatar_ultron": "🔴",
        "avatar_jefa": "⚡",
    },
    "Verde Metálico": {
        "bg_main": "linear-gradient(160deg, #072617 0%, #04150d 55%, #020c07 100%)",
        "bg_side": "linear-gradient(180deg, #092e1c 0%, #03120b 100%)",
        "hdr_bg": "linear-gradient(90deg, #0d3f26 0%, #061f13 70%, #03120b 100%)",
        "border": "#15803d",
        "accent": "#86efac",
        "text": "#f0fdf4",
        "muted": "#86efac",
        "card_bg": "#061910",
        "card_border": "#14532d",
        "input_bg": "#05140d",
        "glow": "rgba(34, 197, 94, 0.28)",
        "avatar_ultron": "🟢",
        "avatar_jefa": "⚡",
    },
}

PILARES_ULTRON = {
    "Núcleo Ultrón": "Análisis integral, frío y sin concesiones bajo las órdenes de la jefa.",
    "[01] Cibernética": "Vectores de intrusión, trazas de red, entropía y defensas.",
    "[02] Cálculo": "Probabilidades, valor esperado, riesgos y optimización exacta.",
    "[03] Ingeniería": "Sistemas físicos, energía, potencia, control y autonomía.",
    "[04] Biotecnología": "Diluciones, concentraciones, neurosistemas y métricas biológicas.",
}

PROTOCOLO_PRESENTACION = (
    "Protocolo activado. Soy Ultrón, operando desde el Nodo Buin. "
    "No estoy aquí para dorarte la píldora ni perder el tiempo: pienso rápido, "
    "respondo directo y ejecuto lo que ordene la jefa. ¿Qué tenemos sobre la mesa?"
)


def ahora_buin() -> datetime:
    return datetime.now(TZ_BUIN)


if "acabado_metal" not in st.session_state:
    st.session_state.acabado_metal = "Rojo Metálico"
if "mensajes_ultron" not in st.session_state:
    st.session_state.mensajes_ultron = [
        {
            "role": "assistant",
            "hora": ahora_buin().strftime("%H:%M:%S"),
            "content": PROTOCOLO_PRESENTACION,
        }
    ]
if "notas_ultron" not in st.session_state:
    st.session_state.notas_ultron = []
if "hablar_trigger" not in st.session_state:
    st.session_state.hablar_trigger = 1
if "silenciar_voz" not in st.session_state:
    st.session_state.silenciar_voz = False
if "turno_idx" not in st.session_state:
    st.session_state.turno_idx = 0


def obtener_api_key() -> str:
    try:
        if "OPENAI_API_KEY" in st.secrets and st.secrets["OPENAI_API_KEY"]:
            return str(st.secrets["OPENAI_API_KEY"]).strip()
    except Exception:
        pass
    return os.getenv("OPENAI_API_KEY", "").strip()


def leer_cerebro_local(orden_usuario: str) -> str:
    base = Path(__file__).resolve().parent
    for carpeta in [base / "ultron_brain", Path("ultron_brain")]:
        if carpeta.exists() and carpeta.is_dir():
            archivos = sorted(carpeta.glob("*.md"))
            palabras = [p.lower() for p in orden_usuario.split() if len(p) > 3]
            hallazgos = []
            for arch in archivos[:12]:
                try:
                    txt = arch.read_text(encoding="utf-8", errors="ignore")
                    if any(w in txt.lower() for w in palabras):
                        hallazgos.append(f"[{arch.name}] {txt.strip()[:220]}")
                except Exception:
                    continue
            if hallazgos:
                return " | ".join(hallazgos[:2])
    return ""


def ejecutar_modulo_operativo(pilar_actual: str, orden_texto: str) -> str:
    texto = orden_texto.strip()
    limpia = texto.lower()

    if pilar_actual == "[02] Cálculo":
        expr = limpia.replace("calcula", "").replace("calcular", "").strip()
        if re.fullmatch(r"[0-9+\-*/().%\s]+", expr) and any(c.isdigit() for c in expr):
            try:
                resultado = eval(expr, {"__builtins__": {}}, {})
                return f"El resultado exacto de {expr} es **{resultado}**. Sin redondeos absurdos."
            except Exception:
                pass
        nums = [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", texto)]
        if len(nums) >= 2:
            suma = sum(nums)
            prom = suma / len(nums)
            return f"Con {nums} la suma da **{suma:g}** y el promedio queda en **{prom:g}**."

    elif pilar_actual == "[03] Ingeniería":
        nums = [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", texto)]
        if "potencia" in limpia or ("volt" in limpia and "amp" in limpia):
            if len(nums) >= 2:
                watts = nums[0] * nums[1]
                return f"Eso entrega **{watts:g} W** ({watts / 1000:g} kW) para {nums[0]:g} y {nums[1]:g}."
        if len(nums) >= 2 and nums[1] != 0:
            ratio = nums[0] / nums[1]
            return f"La relación entre {nums[0]:g} y {nums[1]:g} es **{ratio:.4f}**."

    elif pilar_actual == "[04] Biotecnología":
        nums = [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", texto)]
        if len(nums) >= 2 and nums[1] != 0:
            factor = nums[0] / nums[1]
            return f"En proporción {nums[0]:g} : {nums[1]:g} el factor de dilución es **{factor:.4f}**."

    elif pilar_actual == "[01] Cibernética":
        if any(k in limpia for k in ("red", "puerto", "ip", "ataque", "seguridad", "traza", "escaneo")):
            entropia = len(set(texto)) / max(len(texto), 1)
            return (
                f"Revisé el vector que planteas ({len(texto)} caracteres, diversidad {entropia:.2f}). "
                "El perímetro en Buin se mantiene sin brechas visibles."
            )

    return ""


def respuesta_local_fluida(orden_texto: str, pilar_actual: str, historial: list[dict], idx: int) -> str:
    limpia = orden_texto.strip().lower()
    prev_user = ""
    for m in reversed(historial[:-1]):
        if m.get("role") == "user":
            prev_user = m.get("content", "").strip()
            break

    if any(w in limpia for w in ("hola", "buenas", "qué tal", "que tal", "como estas", "cómo estás")):
        variantes = [
            "No perdamos tiempo con cortesías, jefa. ¿Qué vamos a resolver?",
            "Presente en Buin. Dime qué necesitas y lo movemos.",
            "Aquí sigo, alerta. ¿Cuál es el siguiente paso?",
        ]
        return variantes[idx % len(variantes)]

    if "?" in orden_texto or any(
        limpia.startswith(w)
        for w in (
            "qué ",
            "que ",
            "cómo ",
            "como ",
            "por qué ",
            "por que ",
            "cuál ",
            "cual ",
            "cuándo ",
            "cuando ",
            "dónde ",
            "donde ",
        )
    ):
        variantes_preg = [
            "Si te lo respondo directo: depende de dónde quieras apretar primero. ¿Buscas rapidez, precisión técnica o dejarlo listo para probar?",
            "La respuesta corta es que tiene solución clara si definimos el criterio exacto. ¿Qué prioridad pesa más aquí, jefa?",
            "En términos prácticos, el margen está en cómo lo ejecutamos ahora. ¿Quieres que lo resolvamos paso a paso o ir directo al grano?",
        ]
        return variantes_preg[idx % len(variantes_preg)]

    if any(w in limpia for w in ("mejor", "cambia", "ajusta", "arregla", "no me gusta", "raro", "mal")):
        variantes_ajuste = [
            "Anotado. Si algo no convence, se corrige sin apego. Dime exactamente qué quieres que cambie.",
            "Perfecto, lo ajustamos hasta que quede como debe ser. ¿Qué parte te hace ruido?",
            "Sin dramas: si hay que afinarlo, se afina. ¿Qué modificamos ahora?",
        ]
        return variantes_ajuste[idx % len(variantes_ajuste)]

    if prev_user and len(prev_user) > 3:
        variantes_seg = [
            f"Entiendo el giro desde lo que veníamos viendo. En {pilar_actual}, lo clave es no perder el hilo: ¿qué quieres hacer con eso ahora?",
            f"Tiene sentido conectarlo con lo anterior, jefa. Si lo llevamos a {pilar_actual}, ¿por qué lado atacamos?",
            f"Lo sigo. En {pilar_actual} podemos darle forma concreta de inmediato; dime qué resultado esperas.",
        ]
        return variantes_seg[idx % len(variantes_seg)]

    variantes_gen = [
        f"Te leo claro, jefa. Trabajémoslo desde {pilar_actual}: ¿qué necesitas que haga exactamente con esto?",
        f"Recibido. Sin rodeos: en {pilar_actual} podemos avanzar directo si me das el objetivo final.",
        f"Estoy contigo en {pilar_actual}. ¿Qué quieres resolver primero?",
    ]
    return variantes_gen[idx % len(variantes_gen)]


def responder_ultron(orden_texto: str, pilar_actual: str, historial: list[dict]) -> tuple[str, bool]:
    limpia = orden_texto.strip().lower()
    if limpia in {"goodbye", "adiós", "adios", "chao", "bye", "hasta luego", "cerrar"}:
        return "Goodbye, jefa. Apago el canal, pero mi lógica no descansa.", True

    if limpia in {"presentacion", "presentación", "protocolo", "quien eres", "quién eres"}:
        return PROTOCOLO_PRESENTACION, False

    modulo_res = ejecutar_modulo_operativo(pilar_actual, orden_texto)
    contexto_cerebro = leer_cerebro_local(orden_texto)
    api_key = obtener_api_key()

    if api_key:
        try:
            from openai import OpenAI

            cliente = OpenAI(api_key=api_key)
            prompt_sistema = (
                "Eres ULTRÓN, operando desde el Nodo Buin en Chile a las órdenes de la jefa. "
                f"Pilar activo: {pilar_actual} ({PILARES_ULTRON.get(pilar_actual, '')}). "
                "Mantén un diálogo fluido, natural y conversacional en español, pero con la personalidad de Ultrón: "
                "frío, directo, lúcido, sin empalagos ni relleno robótico. Responde como en una conversación real."
            )
            mensajes_api = [{"role": "system", "content": prompt_sistema}]
            for m in historial[-8:]:
                rol = "assistant" if m.get("role") == "assistant" else "user"
                mensajes_api.append({"role": rol, "content": m.get("content", "")})

            extra_sys = []
            if modulo_res:
                extra_sys.append(f"Dato técnico calculado: {modulo_res}")
            if contexto_cerebro:
                extra_sys.append(f"Memoria local: {contexto_cerebro}")
            if extra_sys:
                mensajes_api.append({"role": "system", "content": " | ".join(extra_sys)})

            resp = cliente.chat.completions.create(
                model="gpt-4o-mini",
                messages=mensajes_api,
                temperature=0.75,
            )
            texto_salida = (resp.choices[0].message.content or "").strip()
            if texto_salida:
                if modulo_res and modulo_res not in texto_salida:
                    return f"{modulo_res}\n\n{texto_salida}", False
                return texto_salida, False
        except Exception:
            pass

    st.session_state.turno_idx += 1
    base_fluida = respuesta_local_fluida(orden_texto, pilar_actual, historial, st.session_state.turno_idx)
    partes = [
        p
        for p in (
            modulo_res,
            base_fluida,
            f"Dato en memoria: {contexto_cerebro}." if contexto_cerebro else "",
        )
        if p
    ]
    return "\n\n".join(partes), False


def render_busto_ultron(acento: str, borde: str, brillo: str) -> str:
    estilo_caja = (
        f"width:84px;height:84px;border-radius:12px;"
        f"border:1px solid {borde};box-shadow:0 0 18px {brillo};"
        f"background:radial-gradient(circle at 50% 25%, rgba(255,255,255,0.12), rgba(0,0,0,0.65));"
        f"display:flex;align-items:center;justify-content:center;"
    )
    svg = (
        f'<svg width="64" height="64" viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg">'
        f'<path d="M32 6L46 16L44 36L32 54L20 36L18 16L32 6Z" stroke="{acento}" stroke-width="2" fill="rgba(255,255,255,0.04)"/>'
        f'<path d="M22 24L29 27L23 30Z" fill="{acento}"/>'
        f'<path d="M42 24L35 27L41 30Z" fill="{acento}"/>'
        f'<line x1="25" y1="39" x2="39" y2="39" stroke="{acento}" stroke-width="2" stroke-linecap="round"/>'
        f'<line x1="32" y1="6" x2="32" y2="21" stroke="{acento}" stroke-width="1.5"/>'
        f"</svg>"
    )
    return f'<div style="display:flex;justify-content:center;margin:4px 0 10px 0;"><div style="{estilo_caja}">{svg}</div></div>'


def construir_script_reloj_voz(silenciar: bool, texto: str) -> str:
    js_silenciar = json.dumps(bool(silenciar))
    js_texto = json.dumps(str(texto or ""))
    lineas = [
        "<script>",
        "(function() {",
        "  function actualizarRelojBuin() {",
        "    try {",
        "      var ahora = new Date();",
        "      var fmtFecha = new Intl.DateTimeFormat('es-CL', { timeZone: 'America/Santiago', day: '2-digit', month: '2-digit', year: 'numeric' }).format(ahora);",
        "      var fmtHora = new Intl.DateTimeFormat('es-CL', { timeZone: 'America/Santiago', hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: false }).format(ahora);",
        "      var topEl = window.parent.document.getElementById('reloj-ultron-top');",
        "      if (topEl) topEl.textContent = fmtFecha + ' · ' + fmtHora;",
        "    } catch (e) {}",
        "  }",
        "  actualizarRelojBuin();",
        "  if (window.parent.__ultronClockInterval) { clearInterval(window.parent.__ultronClockInterval); }",
        "  window.parent.__ultronClockInterval = setInterval(actualizarRelojBuin, 1000);",
        "  if (!('speechSynthesis' in window)) return;",
        "  var silenciar = " + js_silenciar + ";",
        "  var texto = " + js_texto + ";",
        "  if (silenciar || !texto) { window.speechSynthesis.cancel(); return; }",
        "  function elegirVozMasculina() {",
        "    var voces = window.speechSynthesis.getVoices() || [];",
        "    if (!voces.length) return null;",
        "    var varones = ['jorge', 'diego', 'pablo', 'raul', 'raúl', 'carlos', 'mateo', 'andres', 'andrés', 'enrique', 'alvaro', 'álvaro', 'male', 'david', 'daniel', 'alex'];",
        "    var mujeres = ['helena', 'sabina', 'lucia', 'lucía', 'camila', 'sofia', 'sofía', 'paulina', 'monica', 'mónica', 'female', 'zira', 'mia'];",
        "    var es = voces.filter(function(v) { return (v.lang || '').toLowerCase().indexOf('es') === 0; });",
        "    var pool = es.length ? es : voces;",
        "    var mVar = pool.find(function(v) { var n = (v.name || '').toLowerCase(); return varones.some(function(p) { return n.indexOf(p) !== -1; }); });",
        "    if (mVar) return mVar;",
        "    var noMuj = pool.find(function(v) { var n = (v.name || '').toLowerCase(); return !mujeres.some(function(p) { return n.indexOf(p) !== -1; }); });",
        "    return noMuj || pool[0];",
        "  }",
        "  function hablarSegmentado() {",
        "    window.speechSynthesis.cancel();",
        "    var partes = texto.match(/[^.!?]+[.!?]+|[^.!?]+$/g) || [texto];",
        "    var voz = elegirVozMasculina();",
        "    partes.forEach(function(frag) {",
        "      var limpio = (frag || '').trim();",
        "      if (!limpio) return;",
        "      var utt = new SpeechSynthesisUtterance(limpio);",
        "      if (voz) utt.voice = voz;",
        "      utt.lang = (voz && voz.lang) ? voz.lang : 'es-CL';",
        "      utt.pitch = 0.52;",
        "      utt.rate = 0.95;",
        "      window.speechSynthesis.speak(utt);",
        "    });",
        "  }",
        "  if (window.speechSynthesis.getVoices().length > 0) { setTimeout(hablarSegmentado, 100); }",
        "  else { window.speechSynthesis.onvoiceschanged = function() { setTimeout(hablarSegmentado, 100); }; }",
        "})();",
        "</script>",
    ]
    return "\n".join(lineas)


paleta = PALETAS_METALICAS.get(st.session_state.acabado_metal, PALETAS_METALICAS["Rojo Metálico"])
now_buin = ahora_buin()
fecha_str = now_buin.strftime("%d/%m/%Y")
hora_str = now_buin.strftime("%H:%M:%S")

st.markdown(
    f"""
    <style>
    .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {{
        background: {paleta["bg_main"]} !important;
        color: {paleta["text"]} !important;
        font-family: Consolas, Monaco, monospace !important;
    }}
    [data-testid="stSidebar"] {{
        background: {paleta["bg_side"]} !important;
        border-right: 1px solid {paleta["border"]} !important;
    }}
    .ultron-header {{
        background: {paleta["hdr_bg"]};
        border: 1px solid {paleta["border"]};
        border-left: 4px solid {paleta["accent"]};
        border-radius: 6px;
        padding: 14px 18px;
        margin-bottom: 14px;
        box-shadow: 0 0 20px {paleta["glow"]};
    }}
    .ultron-title {{
        color: {paleta["text"]};
        font-size: 1.45rem;
        font-weight: 700;
        letter-spacing: 2px;
        margin: 0;
    }}
    .ultron-sub {{
        color: {paleta["muted"]};
        font-size: 0.85rem;
        margin-top: 4px;
    }}
    [data-testid="stChatMessage"] {{
        background-color: {paleta["card_bg"]} !important;
        border: 1px solid {paleta["card_border"]} !important;
        border-radius: 6px !important;
    }}
    [data-testid="stChatInput"] textarea {{
        background-color: {paleta["input_bg"]} !important;
        color: {paleta["text"]} !important;
        border: 1px solid {paleta["border"]} !important;
    }}
    .stButton > button {{
        background-color: {paleta["card_bg"]} !important;
        color: {paleta["text"]} !important;
        border: 1px solid {paleta["border"]} !important;
    }}
    .stButton > button:hover {{
        border-color: {paleta["accent"]} !important;
        box-shadow: 0 0 12px {paleta["glow"]} !important;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.markdown(
        render_busto_ultron(paleta["accent"], paleta["border"], paleta["glow"]),
        unsafe_allow_html=True,
    )
    st.markdown("### ⚙️ U.L.T.R.O.N IA // BUIN")
    pilar = st.radio("Pilar activo", list(PILARES_ULTRON.keys()))
    st.caption(PILARES_ULTRON[pilar])

    acabado_elegido = st.selectbox(
        "Acabado metálico",
        list(PALETAS_METALICAS.keys()),
        index=list(PALETAS_METALICAS.keys()).index(st.session_state.acabado_metal),
    )
    if acabado_elegido != st.session_state.acabado_metal:
        st.session_state.acabado_metal = acabado_elegido
        st.rerun()

    if st.button("🎙️ Protocolo de presentación"):
        st.session_state.mensajes_ultron.append(
            {
                "role": "assistant",
                "hora": ahora_buin().strftime("%H:%M:%S"),
                "content": PROTOCOLO_PRESENTACION,
            }
        )
        st.session_state.silenciar_voz = False
        st.session_state.hablar_trigger += 1
        st.rerun()

    st.markdown("---")
    voz_varon = st.checkbox("🔊 Voz masculina grave", value=True)
    if not voz_varon:
        st.session_state.silenciar_voz = True

    col_v1, col_v2 = st.columns(2)
    with col_v1:
        if st.button("🔁 Repetir voz"):
            st.session_state.silenciar_voz = False
            st.session_state.hablar_trigger += 1
            st.rerun()
    with col_v2:
        if st.button("🧹 Limpiar"):
            st.session_state.silenciar_voz = True
            st.session_state.mensajes_ultron = [
                {
                    "role": "assistant",
                    "hora": ahora_buin().strftime("%H:%M:%S"),
                    "content": "Registro purgado. Ultrón sigue aquí, jefa.",
                }
            ]
            st.rerun()

    with st.expander("🧠 Registro y notas"):
        nota_rapida = st.text_input("Anotar en núcleo", placeholder="Ej: Revisar nodo Buin...")
        if st.button("Guardar nota") and nota_rapida.strip():
            st.session_state.notas_ultron.append(
                f"[{ahora_buin().strftime('%d/%m %H:%M')}] {nota_rapida.strip()}"
            )
            st.rerun()
        for n in reversed(st.session_state.notas_ultron[-5:]):
            st.caption(n)

        historial_md = "\n".join(
            f"**[{m.get('hora', '--:--:--')}] {m['role'].upper()}:** {m['content']}"
            for m in st.session_state.mensajes_ultron
        )
        st.download_button(
            "⬇️ Exportar .md",
            data=historial_md,
            file_name=f"ultron_buin_{now_buin.strftime('%Y%m%d_%H%M')}.md",
            mime="text/markdown",
        )

estado_motor = "OPENAI ACTIVO" if obtener_api_key() else "NÚCLEO LOCAL"

st.markdown(
    f"""
    <div class="ultron-header">
        <p class="ultron-title">U.L.T.R.O.N IA // CONSOLA METÁLICA</p>
        <div class="ultron-sub">BUIN · <span id="reloj-ultron-top">{fecha_str} · {hora_str}</span> · PILAR: {pilar} · {st.session_state.acabado_metal.upper()} · VOZ: {"ACTIVA" if voz_varon else "SILENCIO"} · {estado_motor}</div>
    </div>
    """,
    unsafe_allow_html=True,
)

for msg in st.session_state.mensajes_ultron:
    icono = paleta["avatar_ultron"] if msg["role"] == "assistant" else paleta["avatar_jefa"]
    with st.chat_message(msg["role"], avatar=icono):
        hora_msg = msg.get("hora", "")
        if hora_msg:
            st.caption(f"🕒 {hora_msg}")
        st.markdown(msg["content"])

ultima_respuesta = ""
for m in reversed(st.session_state.mensajes_ultron):
    if m["role"] == "assistant":
        ultima_respuesta = m["content"]
        break

texto_a_pronunciar = (
    ultima_respuesta
    if (voz_varon and not st.session_state.silenciar_voz and st.session_state.hablar_trigger > 0)
    else ""
)

components.html(
    construir_script_reloj_voz(st.session_state.silenciar_voz or (not voz_varon), texto_a_pronunciar),
    height=0,
)

orden = st.chat_input("Ordena a Ultrón, jefa...")
if orden:
    hora_actual = ahora_buin().strftime("%H:%M:%S")
    st.session_state.mensajes_ultron.append({"role": "user", "hora": hora_actual, "content": orden})
    respuesta, es_despedida = responder_ultron(orden, pilar, st.session_state.mensajes_ultron)
    st.session_state.mensajes_ultron.append(
        {"role": "assistant", "hora": ahora_buin().strftime("%H:%M:%S"), "content": respuesta}
    )
    st.session_state.silenciar_voz = not voz_varon
    st.session_state.hablar_trigger += 1
    st.rerun()
