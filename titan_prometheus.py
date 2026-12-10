import streamlit as st
from brain_engine import init_brain, query_brain, save_note

st.set_page_config(page_title="ULTRON.IA // TITAN PROMETHEUS", layout="wide")
init_brain()
st.markdown(
    """
    <style>
    .stApp {
        background: radial-gradient(circle at top, #1b212c 0%, #0e1117 65%, #090b0f 100%);
        color: #e2e8f0;
    }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #141820 0%, #0c0f14 100%);
        border-right: 1px solid #2d3748;
    }
    [data-testid="stExpander"] {
        background: linear-gradient(145deg, #1c222e, #12161f);
        border: 1px solid #3b475c;
        border-radius: 8px;
    }
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea,
    .stSelectbox > div > div {
        background-color: #11151c !important;
        color: #f1f5f9 !important;
        border: 1px solid #3b475c !important;
        border-radius: 6px !important;
    }
    .stButton > button {
        background: linear-gradient(180deg, #334155 0%, #1e293b 100%);
        color: #f8fafc;
        border: 1px solid #64748b;
        border-radius: 6px;
        font-weight: 600;
    }
    .stButton > button:hover {
        border-color: #94a3b8;
        background: linear-gradient(180deg, #475569 0%, #334155 100%);
    }
    </style>
    """,
    unsafe_allow_html=True,
)
st.title("ULTRON.IA — TITAN PROMETHEUS")
st.caption("Panel operativo conectado al Segundo Cerebro (.md)")

with st.sidebar:
    st.header("Módulos")
    with st.expander("6. SEGUNDO CEREBRO // ULTRON_MAP", expanded=True):
        consulta = st.text_input("Buscar en memoria (.md)", placeholder="Ej: enero, codester, recetas")
        if consulta:
            res = query_brain(consulta)
            if res["status"] == "CITED":
                st.success(f"CITED · `{res['source']}` ({res['ms']} ms)")
                st.markdown(res["content"])
            elif res["status"] == "NEVER STORED":
                st.error(res["content"])
            else:
                st.warning(res["content"])

        st.divider()
        carpeta = st.selectbox("Carpeta", ["projects", "notes", "people"])
        archivo = st.text_input("Nombre archivo", placeholder="ej: plan-enero")
        nota = st.text_area("Contenido", height=90)
        if st.button("Guardar nota", use_container_width=True):
            if archivo and nota:
                ruta = save_note(carpeta, archivo, nota)
                st.toast(f"Guardado en {ruta}")

st.subheader("Proyectos activos — Enero")
col1, col2, col3 = st.columns(3)
with col1:
    st.info("**1. Codester**\n\nListo para cerrar publicación.")
with col2:
    st.info("**2. Mis Recetas**\n\nMeta de lanzamiento: Enero.")
with col3:
    st.info("**3. Montessori**\n\nMeta de lanzamiento: Enero.")
