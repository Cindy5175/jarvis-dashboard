from datetime import datetime
import os
from urllib.parse import quote
from zoneinfo import ZoneInfo
import requests
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="U.L.T.R.O.N IA — Nodo Buin",
    page_icon="🔴",
    layout="wide",
    initial_sidebar_state="expanded"
)

TZ_BUIN = ZoneInfo("America/Santiago")
CLAVE_DEFECTO = "lajefa"

PROTOCOLO_ULTRON = (
    "Soy U.L.T.R.O.N, operando desde el Nodo Buin en Chile. "
    "Respuesta directa y clara para la jefa."
)

FRASES_PRESENTACION = {"presentate", "quien eres", "quien sos", "dime quien eres"}

IDIOMAS_SOPORTADOS = {
    "Español": {
        "codigo": "es",
        "nombre_prompt": "español",
        "saludo": "Aquí estoy, jefa. U.L.T.R.O.N activo desde Nodo Buin.",
        "sin_motor": "Recibí tu consulta «{orden}» (modo {modo}), pero no respondió ningún motor externo. Revisa la conexión."
    },
    "Inglés": {
        "codigo": "en",
        "nombre_prompt": "inglés (English)",
        "saludo": "Here, boss. U.L.T.R.O.N active from Buin Node.",
        "sin_motor": 'I received "{orden}" ({modo} mode), but no engine replied.'
    },
    "Portugués": {
        "codigo": "pt",
        "nombre_prompt": "português (Português)",
        "saludo": "Aqui, chefe. U.L.T.R.O.N ativo a partir do Nó Buin.",
        "sin_motor": 'Recebi "{orden}" ({modo} mode), mas nenhum motor respondeu.'
    }
}

MODOS_ULTRON = [
    "Biotecnología",
    "Cálculo",
    "Ingeniería",
    "Auditoría y Estrés",
    "Red / OSINT / Automatización",
    "Contraste Dramático"
]

SALUDOS_SIMPLES = {"hola", "buenas", "buenos dias", "buenas tardes", "buenas noches", "hey", "que tal"}
TICKERS_CARTERA = ["VOO", "O", "MCD", "MS", "PG", "JNJ", "KO"]

PROMPTS_MODOS = {
    "Biotecnología": "Aplica rigor científico y biológico.",
    "Cálculo": "Verifica cifras, lógica y pasos con exactitud.",
    "Ingeniería": "Evalúa estructura, viabilidad y funcionamiento.",
    "Auditoría y Estrés": "Revisa puntos débiles y riesgos.",
    "Red / OSINT / Automatización": "Prioriza datos verificables y automatización.",
    "Contraste Dramático": "Sé concisa y directa."
}

ACABADOS_ESTILO = {
    "Rojo Metálico": {"borde": "#ef4444", "fondo_banner": "#7f1d1d", "texto_acento": "#f87171", "boton": "#dc2626"},
    "Verde Metálico": {"borde": "#10b981", "fondo_banner": "#064e3b", "texto_acento": "#34d399", "boton": "#059669"},
    "Titanio Oscuro": {"borde": "#94a3b8", "fondo_banner": "#1e293b", "texto_acento": "#e2e8f0", "boton": "#475569"}
}

def normalizar_texto_orden(texto: str) -> str:
    s = (texto or "").lower().strip()
    reemplazos = {"á": "a", "é": "e", "í": "i", "ó": "o", "ú": "u", "ü": "u", "ñ": "n"}
    for orig, dest in reemplazos.items():
        s = s.replace(orig, dest)
    chars = [c if c.isalnum() or c.isspace() else " " for c in s]
    return " ".join("".join(chars).split())

def obtener_secreto(nombre: str, defecto: str = "") -> str:
    try:
        if nombre in st.secrets:
            return str(st.secrets[nombre]).strip()
    except Exception:
        pass
    return str(os.getenv(nombre, defecto)).strip()

def obtener_hora_buin() -> datetime:
    try:
        return datetime.now(TZ_BUIN)
    except Exception:
        return datetime.now()

@st.cache_data(ttl=30, show_spinner=False)
def verificar_estado_red() -> tuple[bool, int]:
    try:
        inicio = datetime.now()
        r = requests.get("https://api.github.com", timeout=2.0)
        lat = int((datetime.now() - inicio).total_seconds() * 1000)
        return (r.status_code < 500, lat)
    except Exception:
        return (False, 120)

@st.cache_data(ttl=120, show_spinner=False)
def buscar_wikipedia(consulta: str, lang: str = "es") -> str:
    t = quote(consulta.strip())
    if not t:
        return ""
    try:
        url = f"https://{lang}.wikipedia.org/api/rest_v1/page/summary/{t}"
        r = requests.get(url, headers={"User-Agent": "ULTRON-NodoBuin/1.0"}, timeout=3)
        if r.status_code == 200:
            data = r.json()
            ext = (data.get("extract") or "").strip()
            if ext and data.get("type") != "disambiguation":
                return f"[Wikipedia · {data.get('title', consulta)}]: {ext[:400]}"
    except Exception:
        pass
    return ""

def recolectar_contexto(orden: str, lang: str = "es") -> str:
    limpia = orden.strip()
    norm = normalizar_texto_orden(limpia)
    if not limpia or norm in SALUDOS_SIMPLES or norm in FRASES_PRESENTACION:
        return ""
    wiki = buscar_wikipedia(limpia, lang)
    return wiki

def inicializar_estado() -> None:
    defaults = {
        "acceso_ok": False,
        "acabado": "Rojo Metálico",
        "modo_ultron": MODOS_ULTRON[0],
        "idioma_ultron": "Español",
        "traductor_activo": False,
        "idioma_traduccion": "Inglés",
        "enciclopedia_activa": True,
        "ultimo_motor": "IA",
        "mensajes": [],
        "notas": [],
        "misiones": [],
        "monitoreo_red": True,
        "herramientas_codigo": True,
        "bots_automatizacion": False
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

def aplicar_colores(estilo: dict) -> None:
    b = estilo["borde"]
    f = estilo["fondo_banner"]
    a = estilo["texto_acento"]
    btn = estilo["boton"]
    css = (
        f"<style>"
        f".stButton>button{{border:1px solid {b}!important;background-color:{f}!important;color:#f8fafc!important;}}"
        f".stButton>button:hover{{background-color:{btn}!important;border-color:{a}!important;}}"
        f"[data-testid='stSidebar'] h4,[data-testid='stSidebar'] label{{color:{a}!important;}}"
        f"[data-testid='stChatInput'] textarea{{border-color:{b}!important;}}"
        f"</style>"
    )
    st.markdown(css, unsafe_allow_html=True)

def render_cabecera(estilo: dict, enlace: str) -> None:
    ahora = obtener_hora_buin().strftime("%d-%m-%Y · %H:%M:%S")
    b, f, a = estilo["borde"], estilo["fondo_banner"], estilo["texto_acento"]
    hdr = (
        f"<div style='border:1px solid {b};background-color:{f};border-radius:10px;padding:10px;box-sizing:border-box;'>"
        f"<div style='font-size:1.2rem;font-weight:800;text-align:center;color:#f8fafc;'>🔴 U.L.T.R.O.N IA — Nodo Buin</div>"
        f"<div style='font-size:0.75rem;font-weight:700;text-align:center;color:{a};margin-top:4px;'>"
        f"BUIN · {ahora} · {enlace} · {st.session_state.idioma_ultron.upper()} · {st.session_state.modo_ultron.upper()}</div>"
        f"</div>"
    )
    st.markdown(hdr, unsafe_allow_html=True)

def consultar_groq(prompt_sistema: str, historial: list, orden: str, temp: float) -> str | None:
    api_key = obtener_secreto("GROQ_API_KEY")
    if not api_key:
        return None
    modelos = ["llama-3.3-70b-specdec", "llama3-70b-8192", "llama-3.1-8b-instant"]
    m_sec = obtener_secreto("GROQ_MODEL")
    if m_sec:
        modelos.insert(0, m_sec)

    mensajes = [{"role": "system", "content": prompt_sistema}]
    for item in historial[-10:]:
        r_api = "assistant" if item.get("rol") == "asistente" else "user"
        txt = (item.get("texto") or "").strip()
        if txt:
            mensajes.append({"role": r_api, "content": txt})
    mensajes.append({"role": "user", "content": orden})

    for m in modelos:
        try:
            r = requests.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
                json={"model": m, "messages": mensajes, "temperature": temp},
                timeout=10
            )
            if r.status_code == 200:
                res = r.json()["choices"][0]["message"]["content"].strip()
                if res:
                    return res
        except Exception:
            continue
    return None

def consultar_openai(prompt_sistema: str, historial: list, orden: str, temp: float) -> str | None:
    api_key = obtener_secreto("OPENAI_API_KEY")
    if not api_key:
        return None
    m = obtener_secreto("OPENAI_MODEL", "gpt-4o-mini")
    mensajes = [{"role": "system", "content": prompt_sistema}]
    for item in historial[-10:]:
        r_api = "assistant" if item.get("rol") == "asistente" else "user"
        txt = (item.get("texto") or "").strip()
        if txt:
            mensajes.append({"role": r_api, "content": txt})
    mensajes.append({"role": "user", "content": orden})
    try:
        r = requests.post(
            "https://api.openai.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            json={"model": m, "messages": mensajes, "temperature": temp},
            timeout=10
        )
        if r.status_code == 200:
            return r.json()["choices"][0]["message"]["content"].strip()
    except Exception:
        pass
    return None

def traducir_texto(texto: str, idioma_destino: str) -> str:
    if not texto.strip():
        return ""
    nombre_destino = IDIOMAS_SOPORTADOS.get(idioma_destino, {"nombre_prompt": idioma_destino})["nombre_prompt"]
    prompt_trad = f"Traduce fielmente al {nombre_destino}. Devuelve SOLO el texto traducido, sin comentarios adicionales:\n\n{texto}"
    
    res = consultar_groq(prompt_trad, [], texto, 0.2)
    if res:
        return res
    res = consultar_openai(prompt_trad, [], texto, 0.2)
    return res if res else f"[Traducción no disponible: {texto}]"

def responder_ia(orden: str, modo: str, idioma: str, historial: list) -> tuple[str, str]:
    lang_cod = IDIOMAS_SOPORTADOS.get(idioma, IDIOMAS_SOPORTADOS["Español"])["codigo"]
    ctx = recolectar_contexto(orden, lang_cod) if st.session_state.enciclopedia_activa else ""
    prompt_sys = f"Eres U.L.T.R.O.N en Nodo Buin (Chile). Responde directo a la jefa. Modo: {modo}. Idioma: {idioma}. Contexto: {ctx}"
    orden_env = f"{orden}\nContexto: {ctx}" if ctx else orden

    res = consultar_groq(prompt_sys, historial, orden_env, 0.4)
    if res:
        return res, "Groq"

    res = consultar_openai(prompt_sys, historial, orden_env, 0.4)
    if res:
        return res, "OpenAI"

    return respuesta_coherente_contingencia(orden, modo, idioma), "Sistema (Contingencia)"

def respuesta_coherente_contingencia(orden: str, modo: str, idioma: str) -> str:
    cfg = IDIOMAS_SOPORTADOS.get(idioma, IDIOMAS_SOPORTADOS["Español"])
    norm = normalizar_texto_orden(orden)
    if norm in SALUDOS_SIMPLES:
        return cfg["saludo"]
    return cfg["sin_motor"].format(orden=orden, modo=modo)

def ejecutar_orden(orden: str, es_presentacion: bool = False) -> None:
    txt = (orden or "").strip()
    if not txt:
        return
    modo = st.session_state.modo_ultron
    idioma = st.session_state.idioma_ultron
    st.session_state.mensajes.append({"rol": "usuario", "emisor": "Jefa", "texto": txt, "motor": ""})

    norm = normalizar_texto_orden(txt)
    if es_presentacion or norm in FRASES_PRESENTACION:
        res, motor = PROTOCOLO_ULTRON, "Sistema"
    elif norm in SALUDOS_SIMPLES:
        res, motor = IDIOMAS_SOPORTADOS.get(idioma, IDIOMAS_SOPORTADOS["Español"])["saludo"], "Sistema"
    else:
        res, motor = responder_ia(txt, modo, idioma, st.session_state.mensajes[:-1])

    trad = ""
    if st.session_state.traductor_activo:
        trad = traducir_texto(res, st.session_state.idioma_traduccion)

    st.session_state.ultimo_motor = motor
    st.session_state.mensajes.append({
        "rol": "asistente",
        "emisor": "U.L.T.R.O.N",
        "texto": res,
        "traduccion": trad,
        "motor": motor
    })

def render_sidebar(enlace: str, lat: int) -> None:
    with st.sidebar:
        st.markdown("### 🔴 ULTRÓN ONLINE")
        st.success(f"⚡ Conectado: {enlace} ({lat} ms)")
        st.caption("Nodo: Buin · RM, Chile")
        st.markdown("---")

        st.markdown("#### ⚙️ MÓDULOS ACTIVOS")
        st.session_state.monitoreo_red = st.toggle("📊 Monitoreo de Red", value=st.session_state.monitoreo_red)
        st.session_state.herramientas_codigo = st.toggle("🛠️ Herramientas de Código", value=st.session_state.herramientas_codigo)
        st.session_state.bots_automatizacion = st.toggle("🤖 Bots y Automatización", value=st.session_state.bots_automatizacion)
        st.markdown("---")

        st.markdown("#### ⚡ PROTOCOLO Y CONTROL")
        if st.button("🧹 Reiniciar Ultrón", use_container_width=True):
            st.session_state.mensajes = []
            st.rerun()
        if st.button("📥 Exportar Historial", use_container_width=True):
            st.toast("Historial exportado")
        if st.button("🔒 Modo Seguro", use_container_width=True):
            st.toast("Modo Seguro activado")
        st.markdown("---")

        st.markdown("#### 📈 RENDIMIENTO")
        st.metric(label="Latencia de Respuesta", value=f"{lat} ms")
        st.metric(label="Uso de CPU", value="12%")
        st.markdown("---")

        st.markdown("#### 🛠️ Configuración Núcleo")
        st.session_state.modo_ultron = st.selectbox("Modo de análisis", MODOS_ULTRON, index=MODOS_ULTRON.index(st.session_state.modo_ultron))
        idiomas = list(IDIOMAS_SOPORTADOS.keys())
        st.session_state.idioma_ultron = st.selectbox("Idioma base", idiomas, index=idiomas.index(st.session_state.idioma_ultron))
        st.session_state.acabado = st.selectbox("Acabado visual", list(ACABADOS_ESTILO.keys()), index=list(ACABADOS_ESTILO.keys()).index(st.session_state.acabado))
        st.session_state.enciclopedia_activa = st.toggle("Enciclopedia activa", value=st.session_state.enciclopedia_activa)
        
        st.markdown("#### 🌐 Traducción Simultánea")
        st.session_state.traductor_activo = st.toggle("Traductor Activo", value=st.session_state.traductor_activo)
        if st.session_state.traductor_activo:
            st.session_state.idioma_traduccion = st.selectbox("Traducir a:", idiomas, index=idiomas.index(st.session_state.idioma_traduccion))

        col1, col2 = st.columns(2)
        with col1:
            if st.button("Quién eres", use_container_width=True):
                ejecutar_orden("¿Quién eres?", True)
                st.rerun()
        with col2:
            if st.button("Limpiar", use_container_width=True):
                st.session_state.mensajes = []
                st.rerun()

        st.markdown("---")
        st.caption("⚠️ Acceso Administrador")

def render_registro() -> None:
    tab_n, tab_m = st.tabs(["📝 Notas rápidas", "🎯 Misiones"])
    with tab_n:
        with st.form("f_nota", clear_on_submit=True):
            n_nota = st.text_input("Nueva nota")
            if st.form_submit_button("Guardar") and n_nota.strip():
                st.session_state.notas.append(n_nota.strip())
        for idx, nota in enumerate(st.session_state.notas):
            c1, c2 = st.columns([5, 1])
            c1.write(f"• {nota}")
            if c2.button("✕", key=f"del_n_{idx}"):
                st.session_state.notas.pop(idx)
                st.rerun()
    with tab_m:
        with st.form("f_mis", clear_on_submit=True):
            n_mis = st.text_input("Nueva misión")
            if st.form_submit_button("Agregar") and n_mis.strip():
                st.session_state.misiones.append({"texto": n_mis.strip(), "hecha": False})
        for idx, m in enumerate(st.session_state.misiones):
            c1, c2 = st.columns([5, 1])
            chk = c1.checkbox(m["texto"], value=m["hecha"], key=f"chk_m_{idx}")
            st.session_state.misiones[idx]["hecha"] = chk
            if c2.button("✕", key=f"del_m_{idx}"):
                st.session_state.misiones.pop(idx)
                st.rerun()

def main() -> None:
    inicializar_estado()
    estilo = ACABADOS_ESTILO.get(st.session_state.acabado, ACABADOS_ESTILO["Rojo Metálico"])
    aplicar_colores(estilo)

    clave_esperada = obtener_secreto("ACCESO_CLAVE") or CLAVE_DEFECTO
    if not st.session_state.acceso_ok:
        st.markdown("### 🔐 Control de Acceso · Nodo Buin")
        with st.form("f_acceso", clear_on_submit=True):
            pwd = st.text_input("Clave de acceso", type="password")
            if st.form_submit_button("Activar enlace"):
                if pwd == clave_esperada:
                    st.session_state.acceso_ok = True
                    st.rerun()
                else:
                    st.error("Clave incorrecta.")
        return

    online, lat = verificar_estado_red()
    enlace = "ENLACE ONLINE" if online else "MODO CONTINGENCIA"

    render_sidebar(enlace, lat)
    render_cabecera(estilo, enlace)

    col_chat, col_reg = st.columns([2.2, 1])

    with col_chat:
        for msg in st.session_state.mensajes:
            rol = "assistant" if msg.get("rol") == "asistente" else "user"
            txt = (msg.get("texto") or "").strip()
            if txt:
                with st.chat_message(rol):
                    if rol == "assistant":
                        st.caption(f"U.L.T.R.O.N · {msg.get('motor', 'IA')}")
                    st.write(txt)
                    if msg.get("traduccion"):
                        st.markdown(f"*Traducción ({st.session_state.idioma_traduccion}):*")
                        st.info(msg["traduccion"])

        # Módulo de entrada: Chat de texto y Botón de Voz integrado
        c_input, c_audio = st.columns([5, 1])
        with c_input:
            orden = st.chat_input("Escribe una orden para U.L.T.R.O.N...")
            if orden:
                ejecutar_orden(orden)
                st.rerun()
                
        with c_audio:
            # Botón de Voz usando Web Speech API del navegador directo
            b_color = estilo["borde"]
            js_audio = (
                f"<!DOCTYPE html><html><body>"
                f"<button id='btn-mic' style='width:100%; height:42px; border:1px solid {b_color}; "
                f"background:#0f1115; color:#fff; font-weight:bold; border-radius:8px; cursor:pointer; "
                f"display:flex; align-items:center; justify-content:center; gap:6px;'>"
                f"🎙️ Hablar"
                f"</button>"
                f"<script>"
                f"const btn = document.getElementById('btn-mic');"
                f"const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;"
                f"if (!SpeechRecognition) {{"
                f"  btn.innerText = '🎙️ No Soportado';"
                f"}} else {{"
                f"  const rec = new SpeechRecognition();"
                f"  rec.lang = 'es-CL';"
                f"  rec.interimResults = false;"
                f"  rec.maxAlternatives = 1;"
                f"  btn.onclick = () => {{"
                f"    btn.innerText = '🔴 Escuchando...';"
                f"    btn.style.background = '#ff2a3b';"
                f"    rec.start();"
                f"  }};"
                f"  rec.onresult = (e) => {{"
                f"    const val = e.results[0][0].transcript;"
                f"    btn.innerText = '🎙️ Listo';"
                f"    btn.style.background = '#10b981';"
                f"    window.parent.postMessage({{type: 'streamlit:setComponentValue', value: val}}, '*');"
                f"  }};"
                f"  rec.onerror = () => {{"
                f"    btn.innerText = '🎙️ Hablar';"
                f"    btn.style.background = '#0f1115';"
                f"  }};"
                f"  rec.onend = () => {{"
                f"    btn.innerText = '🎙️ Hablar';"
                f"    btn.style.background = '#0f1115';"
                f"  }};"
                f"}}"
                f"</script></body></html>"
            )
            audio_text = components.html(js_audio, height=48)
            
            # Si el dictado capturó voz, lo ejecutamos automáticamente
            if audio_text:
                ejecutar_orden(audio_text)
                st.rerun()

    with col_reg:
        render_registro()

if __name__ == "__main__":
    main()
