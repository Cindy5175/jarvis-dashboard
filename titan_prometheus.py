import base64
import json
import os
import re
from urllib.parse import quote
import requests
import streamlit as st
import streamlit.components.v1 as components

VOZ_HOMBRE_DEFECTO = "onwK4e9ZLuTAKqWW03F9"


def _secreto(nombre: str, defecto: str = "") -> str:
    try:
        if nombre in st.secrets and st.secrets[nombre] is not None:
            return str(st.secrets[nombre]).strip().strip('"').strip("'")
    except Exception:
        pass
    return str(os.getenv(nombre, defecto) or "").strip().strip('"').strip("'")


def _limpiar_texto(texto: str, max_chars: int = 450) -> str:
    limpio = re.sub(r"[*`#_~>|]+", " ", texto or "")
    limpio = re.sub(r"https?://\S+", " ", limpio)
    limpio = re.sub(r"\s+", " ", limpio).strip()
    if len(limpio) > max_chars:
        limpio = limpio[:max_chars].rsplit(" ", 1)[0].strip() + "."
    return limpio


def _audio_elevenlabs(texto: str) -> bytes | None:
    api_key = _secreto("ELEVENLABS_API_KEY")
    if not api_key:
        return None
    voz_id = _secreto("ELEVENLABS_VOICE_ID", VOZ_HOMBRE_DEFECTO) or VOZ_HOMBRE_DEFECTO
    modelo = _secreto("ELEVENLABS_MODEL_ID", "eleven_multilingual_v2")
    if not texto:
        return None
    try:
        r = requests.post(
            "https://api.elevenlabs.io/v1/text-to-speech/" + quote(voz_id),
            headers={
                "xi-api-key": api_key,
                "Content-Type": "application/json",
                "Accept": "audio/mpeg",
            },
            json={
                "text": texto,
                "model_id": modelo,
                "voice_settings": {
                    "stability": 0.62,
                    "similarity_boost": 0.80,
                    "style": 0.15,
                    "use_speaker_boost": True,
                },
            },
            timeout=18,
        )
        if r.status_code == 200 and r.content:
            return r.content
    except Exception:
        return None
    return None


def _voz_navegador(texto: str, locale: str, nonce: int) -> None:
    p_txt = json.dumps(texto, ensure_ascii=False)
    p_loc = json.dumps(locale, ensure_ascii=False)
    html = (
        "<!DOCTYPE html><html><body><script>(function(){try{"
        "if(!('speechSynthesis' in window))return;"
        "window.speechSynthesis.cancel();"
        "var u=new SpeechSynthesisUtterance(" + p_txt + ");"
        "u.lang=" + p_loc + ";u.pitch=0.78;u.rate=0.96;u.volume=1.0;"
        "var hints=['male','hombre','jorge','diego','carlos','antonio','mateo','pablo','raul','ricardo','daniel','david','alex'];"
        "var voices=window.speechSynthesis.getVoices()||[];"
        "var pref=(" + p_loc + ").split('-')[0].toLowerCase();"
        "var pool=voices.filter(function(v){return (v.lang||'').toLowerCase().startsWith(pref);});"
        "var chosen=null;"
        "for(var i=0;i<pool.length;i++){var n=(pool[i].name||'').toLowerCase();"
        "for(var h=0;h<hints.length;h++){if(n.indexOf(hints[h])!==-1){chosen=pool[i];break;}}if(chosen)break;}"
        "if(chosen)u.voice=chosen;else if(pool[0])u.voice=pool[0];"
        "window.speechSynthesis.speak(u);}catch(e){}})();</script></body></html>"
    )
    components.html(html, height=0, scrolling=False)
    st.caption("🎙️ Voz masculina del navegador · #" + str(nonce))


def render_voz_sidebar() -> None:
    st.markdown("#### 🎙️ Voz Masculina")
    st.session_state["voz_hombre_activa"] = st.toggle(
        "Habilitar voz de hombre",
        value=bool(st.session_state.get("voz_hombre_activa", False)),
    )
    if st.session_state["voz_hombre_activa"]:
        st.session_state["voz_auto_respuesta"] = st.toggle(
            "Leer respuestas automáticamente",
            value=bool(st.session_state.get("voz_auto_respuesta", False)),
        )
        motor = "ElevenLabs" if _secreto("ELEVENLABS_API_KEY") else "Voz masculina del navegador"
        st.caption("Motor: " + motor)


def hablar_respuesta(texto: str, locale: str = "es-CL", nonce: int = 1) -> None:
    if not st.session_state.get("voz_hombre_activa"):
        return
    limpio = _limpiar_texto(texto)
    if not limpio:
        return
    mp3 = _audio_elevenlabs(limpio)
    if mp3:
        b64 = base64.b64encode(mp3).decode("ascii")
        st.markdown(
            '<audio autoplay controls style="width:100%;height:32px;margin-top:4px;">'
            '<source src="data:audio/mpeg;base64,' + b64 + '" type="audio/mpeg"></audio>',
            unsafe_allow_html=True,
        )
        return
    _voz_navegador(limpio, locale, nonce)
