## Backend - Moteur de recherche de bibliothèque

Ce dossier contient la partie **serveur** de l'application web/mobile :

- **FastAPI** comme framework web.
- **SQLite** (via SQLAlchemy/aiosqlite) pour stocker :
  - Les métadonnées des livres.
  - L'index inversé.
  - Le graphe de Jaccard et les scores de centralité.
  - Les logs de clics / statistiques.
- **NetworkX** pour la partie graphe (Jaccard, pagerank/closeness/betweenness).

### Points d'entrée

- `app/main.py` : point d'entrée de l'API FastAPI (`app`).

Pour lancer le serveur (après installation des dépendances) :

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Après avoir indexé les livres (`python scripts/build_index.py`), tu peux construire le graphe Jaccard et le PageRank pour le classement et les suggestions :

```bash
python scripts/build_jaccard_graph.py
```

