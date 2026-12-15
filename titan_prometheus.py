import wikipedia
from ddgs import DDGS
import yfinance as yf


def buscar_wikipedia(consulta: str, oraciones: int = 3) -> str:
    try:
        wikipedia.set_lang("es")
        return wikipedia.summary(consulta, sentences=oraciones)
    except Exception as e:
        return f"No se pudo consultar Wikipedia: {e}"


def buscar_web(consulta: str, max_resultados: int = 4) -> list:
    try:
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
    """Carga bajo demanda los módulos de visión de U.L.T.R.O.N sin afectar el núcleo."""
    if modulo == "tracking":
        from modules.vision_tracking import VisionTrackerModule
        return VisionTrackerModule(**kwargs)

    if modulo == "speed":
        from modules.vehicle_speed import VehicleSpeedEstimator
        return VehicleSpeedEstimator(**kwargs)

    raise ValueError(f"Módulo de U.L.T.R.O.N no reconocido: {modulo}")
