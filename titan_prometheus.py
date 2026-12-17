import base64
import json
import os
import re
from urllib.parse import quote
import streamlit as st
import streamlit.components.v1 as components
import requests

VOZ_HOMBRE_DEFECTO = "onwK4e9ZLuTAKqWW03F9"


def _obtener_secreto_voz(nombre: str, defecto: str = "") -> str:
    try:
        if nombre in st.secrets and st.secrets[nombre] is not None:
            return str(st.secrets[nombre]).strip().strip('"').strip("'")
    except Exception:
        pass
    return str(os.getenv(nombre, defecto) or "").strip().strip('"').strip("'")


def preparar_texto_voz(texto: str, max_chars: int = 450) -> str:
    limpio = re.sub(r"[*`#_~>|]+", " ", texto or "")
    limpio = re.sub(r"https?://\S+", " ", limpio)
    limpio = re.sub(r"\s+", " ", limpio).strip()
    if len(limpio) > max_chars:
        limpio = limpio[:max_chars].rsplit(" ", 1)[0].strip() + "."
    return limpio


def sintetizar_voz_elevenlabs(texto: str) -> bytes | None:
    api_key = _obtener_secreto_voz("ELEVENLABS_API_KEY")
    if not api_key:
        return None
    voz_id = _obtener_secreto_voz("ELEVENLABS_VOICE_ID", VOZ_HOMBRE_DEFECTO) or VOZ_HOMBRE_DEFECTO
    modelo_id = _obtener_secreto_voz("ELEVENLABS_MODEL_ID", "eleven_multilingual_v2")
    texto_voz = preparar_texto_voz(texto, max_chars=450)
    if not texto_voz:
        return None
    try:
        resp = requests.post(
            "https://api.elevenlabs.io/v1/text-to-speech/" + quote(voz_id),
            headers={
                "xi-api-key": api_key,
                "Content-Type": "application/json",
                "Accept": "audio/mpeg",
            },
            json={
                "text": texto_voz,
                "model_id": modelo_id,
                "voice_settings": {
                    "stability": 0.62,
                    "similarity_boost": 0.80,
                    "style": 0.15,
                    "use_speaker_boost": True,
                },
            },
            timeout=18,
        )
        if resp.status_code == 200 and resp.content:
            return resp.content
    except Exception:
        return None
    return None


def reproducir_voz_navegador(texto: str, locale: str, nonce: int) -> None:
    texto_voz = preparar_texto_voz(texto, max_chars=500)
    if not texto_voz:
        return
    payload_txt = json.dumps(texto_voz, ensure_ascii=False)
    payload_loc = json.dumps(locale, ensure_ascii=False)
    html_voz = (
        "<!DOCTYPE html><html><body style='margin:0;padding:0;background:transparent;'>"
        "<script>(function(){try{if(!('speechSynthesis' in window))return;"
        "window.speechSynthesis.cancel();"
        "var utter=new SpeechSynthesisUtterance(" + payload_txt + ");"
        "utter.lang=" + payload_loc + ";utter.pitch=0.78;utter.rate=0.96;utter.volume=1.0;"
        "var maleHints=['male','hombre','jorge','diego','carlos','antonio','mateo','pablo','raul','ricardo','daniel','david','alex'];"
        "function pickMale(){var voices=window.speechSynthesis.getVoices()||[];"
        "var langPrefix=(" + payload_loc + ").split('-')[0].toLowerCase();"
        "var sameLang=voices.filter(function(v){return (v.lang||'').toLowerCase().startsWith(langPrefix);});"
        "for(var i=0;i<sameLang.length;i++){var n=(sameLang[i].name||'').toLowerCase();"
        "for(var h=0;h<maleHints.length;h++){if(n.indexOf(maleHints[h])!==-1)return sameLang[i];}}"
        "return sameLang[0]||voices[0]||null;}"
        "var v=pickMale();if(v)utter.voice=v;"
        "window.speechSynthesis.speak(utter);}catch(e){}})();</script>"
        "</body></html>"
    )
    components.html(html_voz, height=0, scrolling=False)
    st.caption("🎙️ Voz masculina del navegador · #" + str(nonce))


def emitir_voz_hombre(texto: str, locale: str, nonce: int) -> None:
    audio_mp3 = sintetizar_voz_elevenlabs(texto)
    if audio_mp3:
        b64 = base64.b64encode(audio_mp3).decode("ascii")
        st.markdown(
            f'<audio autoplay controls style="width:100%;height:32px;margin-top:4px;"><source src="data:audio/mpeg;base64,{b64}" type="audio/mpeg"></audio>',
            unsafe_allow_html=True,
        )
        return
    reproducir_voz_navegador(texto, locale, nonce)


def render_controles_voz_sidebar() -> None:
    st.markdown("#### 🎙️ Voz Masculina")
    st.session_state.voz_hombre_activa = st.toggle(
        "Habilitar voz de hombre",
        value=st.session_state.get("voz_hombre_activa", False),
    )
    if st.session_state.voz_hombre_activa:
        st.session_state.voz_auto_respuesta = st.toggle(
            "Leer respuestas automáticamente",
            value=st.session_state.get("voz_auto_respuesta", False),
        )
        tiene_el = bool(_obtener_secreto_voz("ELEVENLABS_API_KEY"))
        st.caption("Motor: ElevenLabs" if tiene_el else "Motor: Voz masculina del navegador")
