"""
Construit le graphe de similarité Jaccard entre livres et calcule le PageRank.

- Chaque livre = ensemble de "mots significatifs" (top N termes par tf dans le doc).
- Jaccard(A, B) = |A ∩ B| / |A ∪ B|.
- Arête entre deux livres si Jaccard >= seuil.
- PageRank sur le graphe → stocké dans data/library.db (table centrality).
- Arêtes stockées dans graph_edges pour les suggestions.

Usage (depuis backend, .venv activé) :
  python scripts/build_jaccard_graph.py
"""

from __future__ import annotations

import sqlite3
from pathlib import Path
from collections import defaultdict

import networkx as nx


def project_root() -> Path:
    return Path(__file__).resolve().parents[2]


def db_path() -> Path:
    return project_root() / "data" / "library.db"


# Nombre max de termes par document pour le set Jaccard (réduit bruit + coût)
TOP_TERMS_PER_DOC = 2000
# Seuil minimal de similarité pour créer une arête
JACCARD_THRESHOLD = 0.02


def load_doc_term_sets(conn: sqlite3.Connection) -> dict[str, set[str]]:
    """Pour chaque doc_id, retourne l'ensemble des top TOP_TERMS_PER_DOC termes (par tf)."""
    cur = conn.execute(
        "SELECT doc_id, term FROM postings ORDER BY doc_id, tf DESC"
    )
    doc_terms: dict[str, list[str]] = defaultdict(list)
    for row in cur.fetchall():
        doc_id, term = row[0], row[1]
        if len(doc_terms[doc_id]) < TOP_TERMS_PER_DOC:
            doc_terms[doc_id].append(term)
    return {doc_id: set(terms) for doc_id, terms in doc_terms.items()}


def jaccard(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    inter = len(a & b)
    union = len(a | b)
    return inter / union if union else 0.0


def pagerank_pure_python(G: nx.Graph, max_iter: int = 100, tol: float = 1e-6) -> dict:
    """PageRank itératif sans numpy (fallback si numpy absent). Graphe non orienté."""
    nodes = list(G.nodes())
    n = len(nodes)
    if n == 0:
        return {}
    d = 0.85
    pr = {u: 1.0 / n for u in nodes}
    for _ in range(max_iter):
        new_pr = {}
        for u in nodes:
            new_pr[u] = (1.0 - d) / n
            for v in G.neighbors(u):
                deg = G.degree(v)
                if deg > 0:
                    new_pr[u] += d * pr.get(v, 0) / deg
        diff = sum(abs(new_pr.get(u, 0) - pr.get(u, 0)) for u in nodes)
        pr = new_pr
        if diff < tol:
            break
    return pr


def main() -> None:
    path_db = db_path()
    if not path_db.exists():
        print(f"Base introuvable: {path_db}. Lance d'abord build_index.py.")
        return

    print("=== Graphe Jaccard + PageRank ===")
    print(f"Base: {path_db}")
    print(f"Top termes par doc: {TOP_TERMS_PER_DOC}, seuil Jaccard: {JACCARD_THRESHOLD}")
    print()

    conn = sqlite3.connect(str(path_db))
    conn.row_factory = sqlite3.Row

    print("Chargement des ensembles de termes par document...")
    doc_sets = load_doc_term_sets(conn)
    doc_ids = list(doc_sets.keys())
    n = len(doc_ids)
    print(f"  {n} documents.")

    print("Calcul des similarités Jaccard et construction du graphe...")
    G = nx.Graph()
    G.add_nodes_from(doc_ids)
    edges_added = 0
    for i in range(n):
        if (i + 1) % 200 == 0:
            print(f"  {i + 1}/{n}...")
        for j in range(i + 1, n):
            d1, d2 = doc_ids[i], doc_ids[j]
            jacc = jaccard(doc_sets[d1], doc_sets[d2])
            if jacc >= JACCARD_THRESHOLD:
                G.add_edge(d1, d2, weight=jacc)
                edges_added += 1
    print(f"  Arêtes ajoutées: {edges_added}.")

    print("Calcul du PageRank...")
    try:
        pr = nx.pagerank(G)
    except ModuleNotFoundError:
        print("  (numpy absent, usage du PageRank itératif pur Python)")
        pr = pagerank_pure_python(G)

    print("Écriture en base (centrality + graph_edges)...")
    conn.execute("DROP TABLE IF EXISTS centrality")
    conn.execute("CREATE TABLE centrality (doc_id TEXT PRIMARY KEY, pagerank REAL)")
    for doc_id, score in pr.items():
        conn.execute("INSERT INTO centrality (doc_id, pagerank) VALUES (?, ?)", (doc_id, score))

    conn.execute("DROP TABLE IF EXISTS graph_edges")
    conn.execute("""
        CREATE TABLE graph_edges (
            doc_id1 TEXT NOT NULL,
            doc_id2 TEXT NOT NULL,
            jaccard REAL NOT NULL,
            PRIMARY KEY (doc_id1, doc_id2)
        )
    """)
    for u, v, data in G.edges(data=True):
        w = data.get("weight", 0.0)
        conn.execute(
            "INSERT INTO graph_edges (doc_id1, doc_id2, jaccard) VALUES (?, ?, ?)",
            (u, v, w),
        )

    conn.commit()
    conn.close()
    print("Terminé.")


if __name__ == "__main__":
    main()
