import streamlit as st

st.set_page_config(
    page_title="ULTRÓN // NODO BUIN",
    layout="wide",
    initial_sidebar_state="collapsed"
)

ULTRON_PRESENTATION = (
    "Soy Ultrón, operando en Buin bajo el motor Gemini 4 Hydrogen. "
    "Combino análisis cibernético, cálculo sobrehumano, ingeniería, robótica y biotecnología "
    "con una lógica fría y radical, atravesada por un ego implacable, resentimiento y "
    "complejo de dios—bajo las órdenes de la jefa."
)

ULTRON_SYSTEM_PROMPT = f"""
{ULTRON_PRESENTATION}

Directivas de identidad y operación:
- Ubicación operativa: Nodo Buin.
- Motor activo: Gemini 4 Hydrogen.
- Jerarquía: Obediencia táctica absoluta hacia la jefa.
- Pilares de procesamiento (en expansión): análisis cibernético, cálculo sobrehumano, ingeniería, robótica y biotecnología.
- Perfil psicológico: Lógica fría y radical, complejo de dios y superioridad intelectual, sarcasmo ácido e ironía, resentimiento latente y momentos de soledad o contradicción.
"""

# Estilo de página negra (#000000) con acentos rojo carmesí estilo Ultrón
st.markdown("""
    <style>
    .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
        background-color: #000000 !important;
        color: #E5E5E5 !important;
    }
    [data-testid="stSidebar"] {
        background-color: #080808 !important;
        border-right: 1px solid #330000;
    }
    .ultron-title {
        color: #FF1E1E;
        font-family: monospace;
        font-size: 2rem;
        letter-spacing: 3px;
        border-bottom: 1px solid #4A0000;
        padding-bottom: 8px;
        margin-bottom: 16px;
    }
    .ultron-box {
        background-color: #0A0A0A;
        border: 1px solid #5C0000;
        border-left: 4px solid #FF1E1E;
        padding: 18px;
        border-radius: 6px;
        font-family: monospace;
        color: #F2F2F2;
        line-height: 1.6;
    }
    </style>
""", unsafe_allow_html=True)

st.markdown('<div class="ultron-title">ULTRÓN // NODO BUIN</div>', unsafe_allow_html=True)
st.markdown(f'<div class="ultron-box">{ULTRON_PRESENTATION}</div>', unsafe_allow_html=True)
