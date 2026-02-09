## Projet MRec – Moteur de recherche de bibliothèque

Ce dépôt contient une application web de moteur de recherche dans une bibliothèque de livres au format texte.

### Architecture générale

- `backend/` : application **FastAPI** (Python) pour la couche serveur :
  - API de recherche simple par mot-clé.
  - API de recherche avancée par expression régulière.
  - API de suggestions basées sur un graphe de similarité (Jaccard).
  - Calcul et stockage des scores de centralité (pagerank/closeness/betweenness).
- `data/` : fichiers de données :
  - `data/books/` : textes des livres en `.txt` (≥ 1664 livres, ≥ 10 000 mots chacun).
  - Autres sous-dossiers optionnels pour les exports (index, graphes, résultats de tests).
- `frontend/` : application web cliente (par ex. React) qui consomme l'API backend.

### Backend (FastAPI)

- Point d'entrée : `backend/app/main.py` expose l'instance FastAPI `app`.
- Dépendances listées dans `backend/requirements.txt`.
- Lancement typique du serveur (dans un terminal) :

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend (exemple avec React + Vite)

Dans le dossier `frontend/` :

```bash
cd frontend
npm create vite@latest . -- --template react
npm install
npm run dev
```

L'application frontend communiquera avec le backend via des appels HTTP (JSON) pour :

- Envoyer les requêtes de recherche.
- Récupérer les résultats classés.
- Récupérer les suggestions.

### Données et indexation

- Les livres seront téléchargés (par ex. depuis Project Gutenberg) et stockés dans `data/books/`.
- Un script d'indexation (à créer) construira :
  - Un index inversé pour la recherche rapide par mot-clé.
  - Un graphe de similarité (Jaccard) entre livres.
  - Les scores de centralité utilisés pour le classement/suggestions.

