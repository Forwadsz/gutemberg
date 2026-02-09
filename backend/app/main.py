import sqlite3
from pathlib import Path

from fastapi import FastAPI, Query
from fastapi.responses import HTMLResponse


def _project_root() -> Path:
    return Path(__file__).resolve().parents[2]


def _db_path() -> Path:
    return _project_root() / "data" / "library.db"


def create_app() -> FastAPI:
    """
    Application factory.

    Expose /health, / (page d'accueil), /api/search (recherche par mot-clé).
    """
    app = FastAPI(
        title="Library Search Engine",
        description="Moteur de recherche de bibliothèque (projet MRec)",
        version="0.1.0",
    )

    project_root = _project_root()
    frontend_index = project_root / "frontend" / "index.html"

    @app.get("/", response_class=HTMLResponse)
    async def root() -> HTMLResponse:
        """
        Sert la page d'accueil front (barre de recherche façon Google).
        """
        if frontend_index.exists():
            return HTMLResponse(frontend_index.read_text(encoding="utf-8"))

        return HTMLResponse(
            "<h1>Moteur de recherche</h1><p>Fichier frontend/index.html introuvable.</p>",
            status_code=500,
        )

    @app.get("/health")
    async def health_check() -> dict:
        return {"status": "ok"}

    @app.get("/api/search")
    async def search(q: str = Query(..., min_length=1)) -> dict:
        """
        Recherche par mot-clé. Retourne les documents contenant le mot,
        triés par nombre d'occurrences (tf) décroissant.
        """
        db = _db_path()
        if not db.exists():
            return {"results": [], "message": "Index non construit. Lance scripts/build_index.py."}

        term = q.strip().lower()
        conn = sqlite3.connect(str(db))
        conn.row_factory = sqlite3.Row
        cur = conn.execute(
            "SELECT doc_id, tf FROM postings WHERE term = ? ORDER BY tf DESC",
            (term,),
        )
        rows = cur.fetchall()
        conn.close()

        results = [{"doc_id": r["doc_id"], "score": r["tf"]} for r in rows]
        return {"results": results, "query": term}

    return app


app = create_app()
