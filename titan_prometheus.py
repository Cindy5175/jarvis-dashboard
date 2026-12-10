import json
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="ULTRÓN // NODO BUIN",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
        background: linear-gradient(160deg, #12161f 0%, #090b10 55%, #050608 100%) !important;
        color: #e2e8f0 !important;
        font-family: Consolas, Monaco, monospace !important;
    }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #171c26 0%, #0b0e14 100%) !important;
        border-right: 1px solid #475569 !important;
    }
    .ultron-header {
        background: linear-gradient(90deg, #1e2532 0%, #11151d 70%, #0b0e14 100%);
        border: 1px solid #64748b;
        border-left: 4px solid #cbd5e1;
        border-radius: 6px;
        padding: 14px 18px;
        margin-bottom: 14px;
    }
    .ultron-title {
        color: #f8fafc;
        font-size: 1.45rem;
        font-weight: 700;
        letter-spacing: 2px;
        margin: 0;
    }
    .ultron-sub {
        color: #94a3b8;
        font-size: 0.85rem;
        margin-top: 4px;
    }
    [data-testid="stChatMessage"] {
        background-color: #0e121a !important;
        border: 1px solid #334155 !important;
        border-radius: 6px !important;
    }
    [data-testid="stChatInput"] textarea {
        background-color: #0d1118 !important;
        color: #f8fafc !important;
        border: 1px solid #64748b !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

PILARES_ULTRON = {
    "Núcleo Ultrón": "Análisis integral, frío y sin concesiones bajo las órdenes de la jefa.",
    "[01] Cibernética": "Vectores de intrusión, trazas de red, entropía y defensas.",
    "[02] Cálculo": "Probabilidades, valor esperado, riesgos y optimización exacta.",
    "[03] Ingeniería": "Sistemas físicos, energía, potencia, control y autonomía.",
    "[04] Biotecnología": "Diluciones, concentraciones, neurosistemas y métricas biológicas.",
}

if "mensajes_ultron" not in st.session_state:
    st.session_state.mensajes_ultron = [
        {
            "role": "assistant",
            "content": "Ultrón en línea en Buin. Habla, jefa; el tiempo de los humanos es limitado.",
        }
    ]
if "ultimo_hablado_ultron" not in st.session_state:
    st.session_state.ultimo_hablado_ultron = ""

with st.sidebar:
    st.markdown("### ⚙️ ULTRÓN // BUIN")
    pilar = st.radio("Pilar activo", list(PILARES_ULTRON.keys()))
    st.caption(PILARES_ULTRON[pilar])
    st.markdown("---")
    voz_varon = st.checkbox("🔊 Voz masculina grave", value=True)
    if st.button("🧹 Limpiar registro"):
        st.session_state.mensajes_ultron = [
            {
                "role": "assistant",
                "content": "Registro purgado. Ultrón sigue aquí, jefa.",
            }
        ]
        st.session_state.ultimo_hablado_ultron = ""
        st.rerun()

st.markdown(
    f"""
    <div class="ultron-header">
        <p class="ultron-title">ULTRÓN // CONSOLA METÁLICA</p>
        <div class="ultron-sub">NODO BUIN · PILAR: {pilar} · VOZ: {"ACTIVA" if voz_varon else "SILENCIO"}</div>
    </div>
    """,
    unsafe_allow_html=True,
)

for msg in st.session_state.mensajes_ultron:
    icono = "🤖" if msg["role"] == "assistant" else "👤"
    with st.chat_message(msg["role"], avatar=icono):
        st.markdown(msg["content"])

ultima_respuesta = ""
for m in reversed(st.session_state.mensajes_ultron):
    if m["role"] == "assistant":
        ultima_respuesta = m["content"]
        break

texto_a_pronunciar = ""
if voz_varon and ultima_respuesta and ultima_respuesta != st.session_state.ultimo_hablado_ultron:
    texto_a_pronunciar = ultima_respuesta
    st.session_state.ultimo_hablado_ultron = ultima_respuesta

bloque_voz_ultron = f"""
<script>
(function() {{
    const texto = {json.dumps(texto_a_pronunciar)};
    if (!texto || !('speechSynthesis' in window)) return;

    function elegirVozMasculina() {{
        const voces = window.speechSynthesis.getVoices() || [];
        if (!voces.length) return null;
        const pistasVarones = ['jorge', 'diego', 'pablo', 'raul', 'raúl', 'carlos', 'mateo', 'andres', 'andrés', 'enrique', 'alvaro', 'álvaro', 'male', 'david', 'daniel', 'alex'];
        const pistasMujeres = ['helena', 'sabina', 'lucia', 'lucía', 'camila', 'sofia', 'sofía', 'paulina', 'monica', 'mónica', 'female', 'zira', 'mia'];
        const es = voces.filter(v => (v.lang || '').toLowerCase().startsWith('es'));
        const pool = es.length ? es : voces;
        return (
            pool.find(v => pistasVarones.some(p => (v.name || '').toLowerCase().includes(p))) ||
            pool.find(v => !pistasMujeres.some(p => (v.name || '').toLowerCase().includes(p))) ||
            pool[0]
        );
    }}

    function hablar() {{
        window.speechSynthesis.cancel();
        const utt = new SpeechSynthesisUtterance(texto);
        const voz = elegirVozMasculina();
        if (voz) utt.voice = voz;
        utt.lang = (voz && voz.lang) ? voz.lang : 'es-CL';
        utt.pitch = 0.55;
        utt.rate = 0.95;
        window.speechSynthesis.speak(utt);
    }}

    if (window.speechSynthesis.getVoices().length > 0) {{
        setTimeout(hablar, 120);
    }} else {{
        window.speechSynthesis.onvoiceschanged = () => setTimeout(hablar, 120);
    }}
}})();
</script>
"""
components.html(bloque_voz_ultron, height=0)

orden = st.chat_input("Ordena a Ultrón, jefa...")
if orden:
    st.session_state.mensajes_ultron.append({"role": "user", "content": orden})
    limpia = orden.strip().lower()
    if limpia in {"goodbye", "adiós", "adios", "chao", "bye"}:
        respuesta = "Goodbye, jefa. Apago el canal, pero mi lógica no descansa."
    else:
        respuesta = f"[{pilar}] Evaluado: «{orden}». Díctame la siguiente instrucción, jefa."
    st.session_state.mensajes_ultron.append({"role": "assistant", "content": respuesta})
    st.rerun()
