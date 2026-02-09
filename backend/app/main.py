import re
import sqlite3
from pathlib import Path
from collections import defaultdict

from fastapi import FastAPI, Query, HTTPException
from fastapi.responses import HTMLResponse


def _project_root() -> Path:
    return Path(__file__).resolve().parents[2]


def _db_path() -> Path:
    return _project_root() / "data" / "library.db"


def _rank_with_centrality(
    conn: sqlite3.Connection,
    results: list[dict],
    alpha_tf: float = 0.7,
) -> list[dict]:
    """Réordonne les résultats en combinant score tf et pagerank (si table centrality)."""
    if not results:
        return results
    try:
        cur = conn.execute(
            "SELECT doc_id, pagerank FROM centrality WHERE doc_id IN ({})".format(
                ",".join("?" * len(results))
            ),
            [r["doc_id"] for r in results],
        )
        pr = {row[0]: row[1] for row in cur.fetchall()}
    except sqlite3.OperationalError:
        return results
    max_tf = max(r["score"] for r in results) or 1
    max_pr = max(pr.values()) or 1
    beta = 1.0 - alpha_tf
    for r in results:
        tf_n = r["score"] / max_tf
        pr_n = (pr.get(r["doc_id"]) or 0) / max_pr
        r["score"] = round(alpha_tf * tf_n + beta * pr_n, 6)
    results.sort(key=lambda x: -x["score"])
    return results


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
        triés par score (tf + centralité PageRank si disponible).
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
        results = [{"doc_id": r["doc_id"], "score": r["tf"]} for r in rows]
        results = _rank_with_centrality(conn, results)
        conn.close()

        return {"results": results, "query": term}

    @app.get("/api/search-advanced")
    async def search_advanced(q: str = Query(..., min_length=1)) -> dict:
        """
        Recherche avancée par expression régulière.
        Cherche dans la table d'index : tous les termes qui matchent le RegEx,
        puis agrège les documents contenant au moins un de ces termes (score = somme des tf).
        """
        db = _db_path()
        if not db.exists():
            return {"results": [], "message": "Index non construit. Lance scripts/build_index.py."}

        pattern = q.strip()
        try:
            regex = re.compile(pattern)
        except re.error as e:
            raise HTTPException(status_code=400, detail=f"Expression régulière invalide: {e}")

        conn = sqlite3.connect(str(db))
        conn.row_factory = sqlite3.Row
        cur = conn.execute("SELECT DISTINCT term FROM postings")
        all_terms = [row["term"] for row in cur.fetchall()]
        matching_terms = [t for t in all_terms if regex.search(t)]

        if not matching_terms:
            conn.close()
            return {"results": [], "query": pattern, "matched_terms": 0}

        doc_scores: dict[str, int] = defaultdict(int)
        for term in matching_terms:
            cur = conn.execute(
                "SELECT doc_id, tf FROM postings WHERE term = ?",
                (term,),
            )
            for row in cur.fetchall():
                doc_scores[row["doc_id"]] += row["tf"]
        results = [
            {"doc_id": doc_id, "score": score}
            for doc_id, score in sorted(doc_scores.items(), key=lambda x: -x[1])
        ]
        results = _rank_with_centrality(conn, results)
        conn.close()
        return {
            "results": results,
            "query": pattern,
            "matched_terms": len(matching_terms),
        }

    @app.get("/api/suggest")
    async def suggest(
        doc_ids: str = Query(..., description="IDs des 2-3 docs les plus pertinents, séparés par des virgules"),
    ) -> dict:
        """
        Suggestion de livres similaires : voisins dans le graphe de Jaccard
        des documents donnés, triés par score Jaccard puis PageRank.
        """
        db = _db_path()
        if not db.exists():
            return {"suggestions": []}
        ids_list = [x.strip() for x in doc_ids.split(",") if x.strip()][:5]
        if not ids_list:
            return {"suggestions": []}

        conn = sqlite3.connect(str(db))
        conn.row_factory = sqlite3.Row
        try:
            cur = conn.execute("SELECT doc_id1, doc_id2, jaccard FROM graph_edges")
            edges = cur.fetchall()
        except sqlite3.OperationalError:
            conn.close()
            return {"suggestions": []}

        seen = set(ids_list)
        neighbor_scores: dict[str, float] = defaultdict(float)
        for row in edges:
            a, b, j = row[0], row[1], row[2]
            if a in seen and b not in seen:
                neighbor_scores[b] = max(neighbor_scores[b], j)
            elif b in seen and a not in seen:
                neighbor_scores[a] = max(neighbor_scores[a], j)

        if not neighbor_scores:
            conn.close()
            return {"suggestions": []}

        try:
            cur = conn.execute(
                "SELECT doc_id, pagerank FROM centrality WHERE doc_id IN ({})".format(
                    ",".join("?" * len(neighbor_scores))
                ),
                list(neighbor_scores.keys()),
            )
            pr = {row[0]: row[1] for row in cur.fetchall()}
        except sqlite3.OperationalError:
            pr = {}
        conn.close()

        suggestions = [
            {"doc_id": doc_id, "jaccard": round(jacc, 4), "pagerank": pr.get(doc_id, 0)}
            for doc_id, jacc in sorted(
                neighbor_scores.items(),
                key=lambda x: (-x[1], -(pr.get(x[0]) or 0)),
            )[:20]
        ]
        return {"suggestions": suggestions}

    return app


app = create_app()
