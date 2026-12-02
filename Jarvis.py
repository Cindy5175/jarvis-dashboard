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


def obtener_api_key_groq() -> str:
    try:
        if "GROQ_API_KEY" in st.secrets:
            clave = str(st.secrets["GROQ_API_KEY"]).strip()
            if clave:
                return clave
    except Exception:
        pass
    return os.environ.get("GROQ_API_KEY", "").strip()


def obtener_cliente_groq():
    api_key = obtener_api_key_groq()
    if not GROQ_AVAILABLE or not api_key:
        return None
    try:
        return Groq(api_key=api_key)
    except Exception:
        return None


def listar_modelos_groq() -> list[str]:
    cliente = obtener_cliente_groq()
    if cliente is None:
        return []
    try:
        resp = cliente.models.list()
        data = getattr(resp, "data", None) or []
        ids = []
        for m in data:
            mid = getattr(m, "id", None) or (m.get("id") if isinstance(m, dict) else None)
            if mid and not any(x in mid.lower() for x in ("whisper", "distil-whisper", "guard", "tts")):
                ids.append(mid)
        return sorted(set(ids))
    except Exception:
        return []


def obtener_modelo_activo() -> str:
    personalizado = st.session_state.get("groq_modelo_manual", "").strip()
    if personalizado:
        return personalizado
    elegido = st.session_state.get("groq_modelo_select", "").strip()
    if elegido:
        return elegido
    disponibles = st.session_state.get("groq_modelos_lista", [])
    return disponibles[0] if disponibles else "llama-3.1-8b-instant"


def invocar_chat_groq(mensajes, temperature=0.3, max_tokens=700):
    if not GROQ_AVAILABLE:
        return None, "Falta instalar la librería 'groq'."
    if not obtener_api_key_groq():
        return None, "No se encontró GROQ_API_KEY en secrets ni en variables de entorno."

    cliente = obtener_cliente_groq()
    if cliente is None:
        return None, "No se pudo inicializar el cliente de Groq."

    modelo_actual = obtener_modelo_activo()
    disponibles = st.session_state.get("groq_modelos_lista", [])
    candidatos = [modelo_actual] + [m for m in disponibles if m != modelo_actual]
    ultimo_error = ""

    for modelo in candidatos:
        try:
            resp = cliente.chat.completions.create(
                model=modelo,
                messages=mensajes,
                temperature=temperature,
                max_tokens=max_tokens,
            )
            texto = (resp.choices[0].message.content or "").strip()
            if texto:
                return texto, None
        except Exception as e:
            ultimo_error = str(e)
            if "model_not_found" in ultimo_error or "404" in ultimo_error:
                continue
            return None, f"Error con '{modelo}': {ultimo_error}"

    return None, f"Error de modelo en Groq: {ultimo_error}"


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


def responder_multilingue(texto_usuario: str, historial=None, etiqueta_idioma=None) -> tuple[str, bool]:
    idioma_lbl, cfg = obtener_config_idioma(etiqueta_idioma)
    mensajes = [
        {
            "role": "system",
            "content": (
                f"Eres un asistente multilingüe útil, claro y natural. "
                f"Responde siempre en {cfg['nombre']} ({cfg['code']})."
            ),
        }
    ]
    for item in (historial or [])[-8:]:
        if item.get("role") in {"user", "assistant"} and item.get("content"):
            mensajes.append({"role": item["role"], "content": item["content"]})
    mensajes.append({"role": "user", "content": texto_usuario})

    salida, err = invocar_chat_groq(mensajes, temperature=0.7, max_tokens=600)
    if salida:
        return salida, True
    return f"[{idioma_lbl}] {err or 'No se pudo generar respuesta.'}", False


def traducir_texto_bajo_demanda(texto_a_traducir: str, idioma_destino_etiqueta: str) -> tuple[str, bool]:
    limpio = (texto_a_traducir or "").strip()
    if not limpio:
        return "", False
    _, cfg_dest = obtener_config_idioma(idioma_destino_etiqueta)
    destino_nombre = cfg_dest["nombre"]

    traduccion, err = invocar_chat_groq(
        [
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
    if traduccion:
        return traduccion, True
    return f"No se pudo completar la traducción: {err}", False


def renderizar_panel_traduccion(texto_sugerido: str = ""):
    st.markdown("#### 🌐 Traductor Bajo Demanda")
    st.session_state.setdefault("texto_a_traducir", texto_sugerido)
    st.session_state.setdefault("resultado_traduccion", "")
    st.session_state.setdefault("traduccion_valida", False)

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
        traduccion, ok = traducir_texto_bajo_demanda(texto_in, idioma_destino)
        st.session_state["resultado_traduccion"] = traduccion
        st.session_state["traduccion_valida"] = ok
        if ok and traduccion:
            programar_voz_idioma(traduccion, idioma_destino)

    if st.session_state.get("resultado_traduccion"):
        if st.session_state.get("traduccion_valida"):
            st.success(st.session_state["resultado_traduccion"])
            if st.button("🔊 Escuchar traducción", key="btn_escuchar_traduccion"):
                programar_voz_idioma(st.session_state["resultado_traduccion"], idioma_destino)
                reproducir_voz_pendiente_idioma()
        else:
            st.warning(st.session_state["resultado_traduccion"])


def renderizar_app_independiente():
    st.set_page_config(page_title="Módulo Idiomas y Traducción", layout="centered")
    st.session_state.setdefault("idioma_sistema", "Español")
    st.session_state.setdefault("voz_activa", True)
    st.session_state.setdefault("chat_multilingue", [])
    st.session_state.setdefault("groq_modelos_lista", [])
    st.session_state.setdefault("groq_modelo_select", "")
    st.session_state.setdefault("groq_modelo_manual", "")

    if not st.session_state["groq_modelos_lista"] and obtener_api_key_groq():
        st.session_state["groq_modelos_lista"] = listar_modelos_groq()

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

        modelos = st.session_state["groq_modelos_lista"]
        if modelos:
            idx_def = 0
            if st.session_state["groq_modelo_select"] in modelos:
                idx_def = modelos.index(st.session_state["groq_modelo_select"])
            st.session_state["groq_modelo_select"] = st.selectbox(
                "Modelo Groq (detectado):",
                modelos,
                index=idx_def,
            )
        if st.button("🔄 Actualizar modelos Groq", use_container_width=True):
            st.session_state["groq_modelos_lista"] = listar_modelos_groq()
            st.rerun()

        st.text_input(
            "ID modelo manual (opcional):",
            value=st.session_state["groq_modelo_manual"],
            placeholder="Ej. llama-3.1-8b-instant",
            key="groq_modelo_manual",
        )

    renderizar_panel_traduccion()
    st.divider()

    for msg in st.session_state["chat_multilingue"]:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    entrada = st.chat_input("Escribe tu mensaje en cualquier idioma...")
    if entrada:
        st.session_state["chat_multilingue"].append({"role": "user", "content": entrada})
        respuesta, ok = responder_multilingue(
            entrada,
            historial=st.session_state["chat_multilingue"],
            etiqueta_idioma=st.session_state["idioma_sistema"],
        )
        st.session_state["chat_multilingue"].append({"role": "assistant", "content": respuesta})
        if ok:
            programar_voz_idioma(respuesta, st.session_state["idioma_sistema"])
        st.rerun()

    reproducir_voz_pendiente_idioma()


if __name__ == "__main__":
    renderizar_app_independiente()
