import base64
from pathlib import Path
import streamlit as st

st.set_page_config(page_title="ULTRÓN // NODO BUIN", layout="wide")

st.markdown(
    """
    <style>
    .stApp { background-color: #05070A; color: #F1F5F9; font-family: monospace; }
    [data-testid="stSidebar"] { background-color: #0B0F17; }
    .ultron-logo {
        width: 96px;
        height: 96px;
        margin: 6px auto 12px auto;
        border-radius: 50%;
        overflow: hidden;
        border: 2px solid #94A3B8;
        box-shadow: 0 0 16px rgba(148, 163, 184, 0.35);
    }
    .ultron-logo img {
        width: 100%;
        height: 100%;
        object-fit: cover;
        object-position: center 20%;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def obtener_logo() -> str:
    base = Path(__file__).resolve().parent
    candidatos = [
        base / "ultron_logo.jpg",
        base / "ultron_logo.jpeg",
        base / "ultron_logo.png",
        base / "assets" / "ultron_logo.jpg",
        base / "assets" / "ultron_logo.jpeg",
        base / "assets" / "ultron_logo.png",
        Path("ultron_logo.jpg"),
        Path("ultron_logo.jpeg"),
        Path("ultron_logo.png"),
        Path("assets/ultron_logo.jpg"),
        Path("assets/ultron_logo.jpeg"),
        Path("assets/ultron_logo.png"),
    ]
    for p in candidatos:
        if p.exists() and p.is_file():
            mime = "image/png" if p.suffix.lower() == ".png" else "image/jpeg"
            return f"data:{mime};base64,{base64.b64encode(p.read_bytes()).decode()}"

    for carpeta in [base, base / "assets", Path("."), Path("assets")]:
        if carpeta.exists() and carpeta.is_dir():
            for ext in ("*.jpg", "*.jpeg", "*.png", "*.webp", "*.JPG", "*.JPEG", "*.PNG"):
                archivos = list(carpeta.glob(ext))
                if archivos:
                    f = archivos[0]
                    mime = "image/png" if f.suffix.lower() == ".png" else "image/jpeg"
                    return f"data:{mime};base64,{base64.b64encode(f.read_bytes()).decode()}"
    return ""


with st.sidebar:
    logo = obtener_logo()
    if logo:
        st.markdown(f'<div class="ultron-logo"><img src="{logo}" alt="ULTRÓN" /></div>', unsafe_allow_html=True)
    else:
        st.caption("⚠️ Sube la imagen como `ultron_logo.jpg` (o `.png`) en el repo.")
    st.title("⚡ NODO BUIN // ULTRÓN")
    modulo = st.radio(
        "Módulo activo",
        ["Núcleo Central", "[01] Cibernética", "[02] Cálculo", "[03] Ingeniería", "[04] Biotech"],
    )
    voz = st.checkbox("🔊 Voz activa", value=True)

st.header("U.L.T.R.Ó.N. // NÚCLEO ACTIVO")
st.caption(f"Módulo: {modulo} · Voz: {'ON' if voz else 'OFF'}")

if "msgs" not in st.session_state:
    st.session_state.msgs = [
        {"role": "assistant", "content": "Núcleo estable en Buin, jefa. ¿Qué ejecutamos?"}
    ]

for m in st.session_state.msgs:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])

orden = st.chat_input("Escribe tu orden, jefa...")
if orden:
    st.session_state.msgs.append({"role": "user", "content": orden})
    st.session_state.msgs.append(
        {"role": "assistant", "content": f"Recibido en {modulo}: «{orden}». Listo para procesar."}
    )
    st.rerun()
