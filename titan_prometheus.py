import re
import streamlit.components.v1 as components


def preparar_texto_voz(texto: str) -> str:
    limpio = re.sub(r"\[[^\]]*\]", " ", texto)
    limpio = limpio.replace("U.L.T.R.O.N", "Ultrón").replace("«", "").replace("»", "")
    limpio = re.sub(r"\s+", " ", limpio).strip()
    return limpio[:900]


def reproducir_voz_navegador(texto: str, voz_grave: bool) -> None:
    limpio = preparar_texto_voz(texto).replace("\\", "\\\\").replace("'", "\\'").replace("\n", " ")
    if not limpio:
        return
    pitch = "0.72" if voz_grave else "1.0"
    rate = "0.95" if voz_grave else "1.02"
    components.html(
        f"""
        <script>
        (function() {{
            if (!('speechSynthesis' in window)) return;
            window.speechSynthesis.cancel();
            const utter = new SpeechSynthesisUtterance('{limpio}');
            utter.lang = 'es-CL';
            utter.pitch = {pitch};
            utter.rate = {rate};
            const voices = window.speechSynthesis.getVoices();
            const esVoice = voices.find(v => v.lang && v.lang.toLowerCase().startsWith('es'));
            if (esVoice) utter.voice = esVoice;
            window.speechSynthesis.speak(utter);
        }})();
        </script>
        """,
        height=0,
    )
