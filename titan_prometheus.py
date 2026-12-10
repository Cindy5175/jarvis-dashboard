import streamlit as st
from brain_engine import init_brain, query_brain, save_note

st.set_page_config(page_title="ULTRON.IA // TITAN PROMETHEUS", layout="wide")
init_brain()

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
