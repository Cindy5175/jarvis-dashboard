import json
import os
import re
import streamlit as st
import streamlit.components.v1 as components

try:
    from groq import Groq
    GROQ_AVAILABLE = True
except Exception:
    Groq = None
    GROQ_AVAILABLE = False


IDIOMAS_DISPONIBLES = {
    "Español": {"code": "es-ES", "nombre": "español"},
    "English": {"code": "en-US", "nombre": "English"},
    "Français": {"code": "fr-FR", "nombre": "français"},
    "Português": {"code": "pt-BR", "nombre": "português"},
    "Italiano": {"code": "it-IT", "nombre": "italiano"},
    "Deutsch": {"code": "de-DE", "nombre": "Deutsch"},
}
OPCIONES_IDIOMA = list(IDIOMAS_DISPONIBLES.keys())


def obtener_cliente_groq():
    api_key = ""
    try:
        if "GROQ_API_KEY" in st.secrets:
            api_key = str(st.secrets["GROQ_API_KEY"]).strip()
    except Exception:
        api_key = ""
    if not api_key:
        api_key = os.environ.get("GROQ_API_KEY", "").strip()
    if GROQ_AVAILABLE and api_key:
        try:
            return Groq(api_key=api_key)
        except Exception:
            return None
    return None


def obtener_config_idioma(etiqueta_idioma=None):
    etiqueta = etiqueta_idioma or st.session_state.get("idioma_sistema", "Español")
    if etiqueta not in IDIOMAS_DISPONIBLES:
        etiqueta = "Español"
    return etiqueta, IDIOMAS_DISPONIBLES[etiqueta]


def limpiar_texto_para_voz(texto: str) -> str:
    limpio = re.sub(r"^\[[^\]]+\]\s*", "", texto or "")
    limpio = re.sub(r"\[[^\]]+\]\([^)]+\)", " enlace ", limpio)
    limpio = re.sub(r"https?://\S+", " enlace ", limpio)
    limpio = re.sub(r"[*_`#>\[\]|]+", " ", limpio)
    limpio = re.sub(r"\s+", " ", limpio).strip()
    return limpio[:900]


def programar_voz_idioma(texto: str, etiqueta_idioma=None):
    if st.session_state.get("voz_activa", True):
        _, cfg = obtener_config_idioma(etiqueta_idioma)
        limpio = limpiar_texto_para_voz(texto)
        if limpio:
            st.session_state["pendiente_voz_idioma"] = {
                "texto": limpio,
                "idioma": cfg["code"],
            }


def reproducir_voz_pendiente_idioma():
    pendiente = st.session_state.get("pendiente_voz_idioma")
    if not pendiente or not st.session_state.get("voz_activa", True):
        return
    st.session_state["pendiente_voz_idioma"] = None
    txt_json = json.dumps(pendiente["texto"])
    lang = pendiente["idioma"]
    lang_prefix = lang.split("-")[0]
    js_voz = (
        "<script>(function(){try{if(!('speechSynthesis' in window))return;"
        "window.speechSynthesis.cancel();"
        "const voices=window.speechSynthesis.getVoices()||[];"
        f"const pool=voices.filter(v=>new RegExp('^{lang_prefix}(-|_|$)','i').test(v.lang||''));"
        "const elegido=(pool.length?pool:voices).find(v=>/male|hombre|man|jorge|diego|carlos|daniel|thomas|lucas|marco/i.test(v.name||''))||pool[0]||voices[0];"
        f"const u=new SpeechSynthesisUtterance({txt_json});"
        f"u.lang={json.dumps(lang)};u.rate=1.0;u.pitch=0.95;"
        "if(elegido)u.voice=elegido;"
        "window.speechSynthesis.speak(u);"
        "}catch(e){}})();</script>"
    )
    try:
        components.html(js_voz, height=1)
    except Exception:
        pass


def responder_multilingue(texto_usuario: str, historial=None, etiqueta_idioma=None) -> str:
    idioma_lbl, cfg = obtener_config_idioma(etiqueta_idioma)
    lang_nombre = cfg["nombre"]
    lang_code = cfg["code"]
    cliente = obtener_cliente_groq()

    if cliente is not None:
        try:
            mensajes = [
                {
                    "role": "system",
                    "content": (
                        f"Eres un asistente multilingüe útil, claro y natural. "
                        f"Responde siempre en {lang_nombre} ({lang_code})."
                    ),
                }
            ]
            for item in (historial or [])[-8:]:
                if item.get("role") in {"user", "assistant"} and item.get("content"):
                    mensajes.append({"role": item["role"], "content": item["content"]})
            mensajes.append({"role": "user", "content": texto_usuario})

            resp = cliente.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=mensajes,
                temperature=0.7,
                max_tokens=600,
            )
            salida = (resp.choices[0].message.content or "").strip()
            if salida:
                return salida
        except Exception:
            pass

    return f"[{idioma_lbl}] Recibido: {texto_usuario} (configura GROQ_API_KEY para respuestas IA en vivo)."


def traducir_texto_bajo_demanda(texto_a_traducir: str, idioma_destino_etiqueta: str) -> str:
    limpio = (texto_a_traducir or "").strip()
    if not limpio:
        return ""
    _, cfg_dest = obtener_config_idioma(idioma_destino_etiqueta)
    destino_nombre = cfg_dest["nombre"]
    cliente = obtener_cliente_groq()

    if cliente is None:
        return (
            f"Configura GROQ_API_KEY para traducir automáticamente a {destino_nombre}. "
            f"Texto original: {limpio}"
        )

    try:
        resp = cliente.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "system",
                    "content": (
                        f"Eres un traductor profesional. Traduce el texto del usuario a {destino_nombre} "
                        "manteniendo el tono, sentido y formato originales. "
                        "Devuelve únicamente la traducción, sin introducciones ni explicaciones."
                    ),
                },
                {"role": "user", "content": limpio},
            ],
            temperature=0.2,
            max_tokens=800,
        )
        return (resp.choices[0].message.content or "").strip()
    except Exception as e:
        return f"No se pudo completar la traducción: {e}"


def renderizar_panel_traduccion(texto_sugerido: str = ""):
    st.markdown("#### 🌐 Traductor Bajo Demanda")
    st.session_state.setdefault("texto_a_traducir", texto_sugerido)
    st.session_state.setdefault("resultado_traduccion", "")

    if texto_sugerido and not st.session_state.get("texto_a_traducir"):
        st.session_state["texto_a_traducir"] = texto_sugerido

    texto_in = st.text_area(
        "Texto a traducir:",
        value=st.session_state["texto_a_traducir"],
        height=90,
        placeholder="Escribe o pega el texto que quieres traducir...",
        key="area_texto_traducir",
    )
    st.session_state["texto_a_traducir"] = texto_in

    c1, c2 = st.columns([2, 1])
    idioma_destino = c1.selectbox(
        "Traducir a:",
        OPCIONES_IDIOMA,
        index=1 if "English" in OPCIONES_IDIOMA else 0,
        key="sel_idioma_destino_tr",
    )
    if c2.button("🌐 Traducir", key="btn_ejecutar_traduccion", use_container_width=True):
        traduccion = traducir_texto_bajo_demanda(texto_in, idioma_destino)
        st.session_state["resultado_traduccion"] = traduccion
        programar_voz_idioma(traduccion, idioma_destino)

    if st.session_state.get("resultado_traduccion"):
        st.success(st.session_state["resultado_traduccion"])
        if st.button("🔊 Escuchar traducción", key="btn_escuchar_traduccion"):
            programar_voz_idioma(st.session_state["resultado_traduccion"], idioma_destino)
            reproducir_voz_pendiente_idioma()


def renderizar_app_independiente():
    st.set_page_config(page_title="Módulo Idiomas y Traducción", layout="centered")
    st.session_state.setdefault("idioma_sistema", "Español")
    st.session_state.setdefault("voz_activa", True)
    st.session_state.setdefault("chat_multilingue", [])

    st.title("🌐 Asistente Multilingüe y Traductor")

    with st.sidebar:
        st.session_state["idioma_sistema"] = st.selectbox(
            "Idioma del chat:",
            OPCIONES_IDIOMA,
            index=OPCIONES_IDIOMA.index(st.session_state["idioma_sistema"]),
        )
        st.session_state["voz_activa"] = st.checkbox(
            "Reproducir voz",
            value=st.session_state["voz_activa"],
        )

    renderizar_panel_traduccion()
    st.divider()

    for msg in st.session_state["chat_multilingue"]:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    entrada = st.chat_input("Escribe tu mensaje en cualquier idioma...")
    if entrada:
        st.session_state["chat_multilingue"].append({"role": "user", "content": entrada})
        respuesta = responder_multilingue(
            entrada,
            historial=st.session_state["chat_multilingue"],
            etiqueta_idioma=st.session_state["idioma_sistema"],
        )
        st.session_state["chat_multilingue"].append({"role": "assistant", "content": respuesta})
        programar_voz_idioma(respuesta, st.session_state["idioma_sistema"])
        st.rerun()

    reproducir_voz_pendiente_idioma()


if __name__ == "__main__":
    renderizar_app_independiente()
