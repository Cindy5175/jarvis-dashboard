import streamlit as st
import numpy as np


def _decodificar_imagen(archivo):
    import cv2

    file_bytes = np.asarray(bytearray(archivo.read()), dtype=np.uint8)
    return cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)


def _detectar_por_clase(imagen_bgr: np.ndarray, clases_objetivo: list[str], conf: float = 0.25):
    import cv2
    from ultralytics import YOLO

    if "ultron_yolo_model" not in st.session_state:
        st.session_state.ultron_yolo_model = YOLO("yolo11n.pt")

    model = st.session_state.ultron_yolo_model
    results = model.predict(imagen_bgr, conf=conf, imgsz=640, verbose=False)
    anotada = imagen_bgr.copy()
    detecciones = []

    if results and results[0].boxes is not None:
        boxes = results[0].boxes.xyxy.cpu().numpy()
        cls_ids = results[0].boxes.cls.int().cpu().tolist()
        confs = results[0].boxes.conf.cpu().tolist()
        names = results[0].names

        for box, cls_id, score in zip(boxes, cls_ids, confs):
            etiqueta = names.get(cls_id, str(cls_id))
            if etiqueta in clases_objetivo:
                x1, y1, x2, y2 = map(int, box)
                detecciones.append({
                    "clase": etiqueta,
                    "confianza": round(float(score), 2),
                    "bbox": [x1, y1, x2, y2],
                })
                cv2.rectangle(anotada, (x1, y1), (x2, y2), (0, 220, 255), 2)
                cv2.putText(
                    anotada,
                    f"{etiqueta} {score:.2f}",
                    (x1, max(20, y1 - 8)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.55,
                    (0, 220, 255),
                    2,
                )

    return anotada, detecciones


# =========================================================
# 1. MÓDULO DE LOCALIZACIÓN DE VEHÍCULOS
# =========================================================
def render_modulo_vehiculos():
    import cv2

    st.subheader("1. Localización de Vehículos")
    conf_v = st.slider("Confianza vehículos", 0.1, 0.9, 0.25, 0.05, key="conf_vehiculos")
    img_v = st.file_uploader(
        "Sube una imagen o captura para localizar vehículos",
        type=["jpg", "jpeg", "png"],
        key="up_vehiculos",
    )

    if img_v is not None:
        frame = _decodificar_imagen(img_v)
        clases_vehiculos = ["car", "motorcycle", "bus", "truck"]
        anotada, dets = _detectar_por_clase(frame, clases_vehiculos, conf=conf_v)
        st.image(
            cv2.cvtColor(anotada, cv2.COLOR_BGR2RGB),
            caption=f"Vehículos detectados: {len(dets)}",
            use_container_width=True,
        )
        st.json(dets)


# =========================================================
# 2. MÓDULO DE LOCALIZACIÓN DE PERSONAS
# =========================================================
def render_modulo_personas():
    import cv2

    st.subheader("2. Localización de Personas")
    conf_p = st.slider("Confianza personas", 0.1, 0.9, 0.25, 0.05, key="conf_personas")
    img_p = st.file_uploader(
        "Sube una imagen o captura para localizar personas",
        type=["jpg", "jpeg", "png"],
        key="up_personas",
    )

    if img_p is not None:
        frame = _decodificar_imagen(img_p)
        anotada, dets = _detectar_por_clase(frame, ["person"], conf=conf_p)
        st.image(
            cv2.cvtColor(anotada, cv2.COLOR_BGR2RGB),
            caption=f"Personas detectadas: {len(dets)}",
            use_container_width=True,
        )
        st.json(dets)


# =========================================================
# 3. RESTO DE FUNCIONES DEL NÚCLEO (WIKIPEDIA, WEB, MERCADOS, MÓDULOS)
# =========================================================
def buscar_wikipedia(consulta: str, oraciones: int = 3) -> str:
    try:
        import wikipedia

        wikipedia.set_lang("es")
        return wikipedia.summary(consulta, sentences=oraciones)
    except Exception as e:
        return f"No se pudo consultar Wikipedia: {e}"


def buscar_web(consulta: str, max_resultados: int = 4) -> list:
    try:
        from ddgs import DDGS

        resultados = []
        with DDGS() as ddgs:
            for r in ddgs.text(consulta, max_results=max_resultados):
                resultados.append({
                    "titulo": r.get("title", ""),
                    "enlace": r.get("href", ""),
                    "resumen": r.get("body", ""),
                })
        return resultados
    except Exception as e:
        return [{"error": f"Error en búsqueda web: {e}"}]


def consultar_activo(ticker: str) -> dict:
    try:
        import yfinance as yf

        activo = yf.Ticker(ticker)
        info = activo.fast_info
        return {
            "ticker": ticker.upper(),
            "ultimo_precio": getattr(info, "last_price", None),
            "moneda": getattr(info, "currency", None),
        }
    except Exception as e:
        return {"ticker": ticker.upper(), "error": str(e)}


def cargar_modulo_ultron(modulo: str, **kwargs):
    if modulo == "tracking":
        from modules.vision_tracking import VisionTrackerModule
        return VisionTrackerModule(**kwargs)

    if modulo == "speed":
        from modules.vehicle_speed import VehicleSpeedEstimator
        return VehicleSpeedEstimator(**kwargs)

    raise ValueError(f"Módulo no reconocido: {modulo}")


def render_resto_nucleo():
    st.subheader("3. Consultas, Búsqueda y Mercados")

    wiki_q = st.text_input("Consulta en Wikipedia", key="wiki_q")
    if st.button("Buscar en Wikipedia", key="btn_wiki") and wiki_q.strip():
        st.write(buscar_wikipedia(wiki_q.strip()))

    web_q = st.text_input("Búsqueda web (DDGS)", key="web_q")
    if st.button("Buscar en Web", key="btn_web") and web_q.strip():
        st.write(buscar_web(web_q.strip(), max_resultados=3))

    ticker_q = st.text_input("Ticker de mercado (ej. AAPL, BTC-USD)", key="ticker_q")
    if st.button("Consultar activo", key="btn_ticker") and ticker_q.strip():
        st.json(consultar_activo(ticker_q.strip()))


# =========================================================
# EJECUCIÓN PRINCIPAL EN ORDEN
# =========================================================
st.set_page_config(page_title="U.L.T.R.O.N", layout="wide")
st.title("U.L.T.R.O.N")

with st.expander("1. Localización de Vehículos", expanded=True):
    render_modulo_vehiculos()

with st.expander("2. Localización de Personas", expanded=True):
    render_modulo_personas()

with st.expander("3. Resto del Núcleo (Wikipedia, Web, Mercados)", expanded=True):
    render_resto_nucleo()

