from brain_engine import init_brain, query_brain, save_note
import os
import time
from pathlib import Path

BRAIN_DIR = Path("ultron_brain")
FOLDERS = ["notes", "people", "projects"]
SENSITIVE_KEYWORDS = ["api_key", "apikey", "password", "contraseña", "secret", "token", "ssh"]


def init_brain():
    """Asegura que la estructura base del Segundo Cerebro exista."""
    BRAIN_DIR.mkdir(exist_ok=True)
    for folder in FOLDERS:
        (BRAIN_DIR / folder).mkdir(exist_ok=True)


def load_startup_context() -> str:
    """Carga ULTRON_MAP.md, MEMORY.md y DECISIONS.md al iniciar."""
    init_brain()
    core_files = ["ULTRON_MAP.md", "MEMORY.md", "DECISIONS.md"]
    context_parts = []
    for fname in core_files:
        fpath = BRAIN_DIR / fname
        if fpath.exists():
            context_parts.append(f"--- {fname} ---\n{fpath.read_text(encoding='utf-8')}")
    return "\n\n".join(context_parts)


def query_brain(question: str) -> dict:
    """
    Busca en los archivos .md y devuelve resultado trazable:
    - CITED: encontrado con archivo fuente
    - NEVER STORED: consulta sobre credenciales sensibles
    - NOT FOUND: sin respaldo en archivos locales
    """
    t0 = time.perf_counter()
    q_lower = question.lower()

    if any(word in q_lower for word in SENSITIVE_KEYWORDS):
        elapsed = round((time.perf_counter() - t0) * 1000, 1)
        return {
            "status": "NEVER STORED",
            "source": None,
            "content": "Por regla de seguridad, claves y credenciales nunca se almacenan en ultron_brain.",
            "ms": elapsed,
        }

    init_brain()
    keywords = [w.strip("¿?.,!:") for w in q_lower.split() if len(w) > 3]
    best_match = None
    best_score = 0

    for md_file in BRAIN_DIR.rglob("*.md"):
        if md_file.name == "ULTRON_MAP.md":
            continue
        text = md_file.read_text(encoding="utf-8")
        text_lower = text.lower()
        score = sum(1 for kw in keywords if kw in text_lower)
        if score > best_score:
            best_score = score
            best_match = (md_file.relative_to(BRAIN_DIR).as_posix(), text)

    elapsed = round((time.perf_counter() - t0) * 1000, 1)

    if best_match and best_score > 0:
        return {
            "status": "CITED",
            "source": best_match[0],
            "content": best_match[1],
            "ms": elapsed,
        }

    return {
        "status": "NOT FOUND",
        "source": None,
        "content": "No hay registro sobre esto en ultron_brain/. Puedes crear una nota nueva.",
        "ms": elapsed,
    }


def save_note(folder: str, slug_name: str, body: str) -> str:
    """Crea o actualiza un archivo .md en minúsculas con guiones."""
    init_brain()
    clean_slug = slug_name.strip().lower().replace(" ", "-")
    if not clean_slug.endswith(".md"):
        clean_slug += ".md"
    target = (BRAIN_DIR / folder / clean_slug) if folder in FOLDERS else (BRAIN_DIR / clean_slug)
    target.write_text(body.strip() + "\n", encoding="utf-8")
    return target.relative_to(BRAIN_DIR).as_posix()
