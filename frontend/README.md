## Frontend - Moteur de recherche de bibliothèque

Ce dossier contiendra la partie **client** (application web) du projet.

Technologie recommandée :

- **React** (par exemple avec Vite) pour construire une SPA :
  - Page de recherche.
  - Affichage des résultats avec classement.
  - Bloc de suggestions.

Exemple de création avec Vite (à lancer dans ce dossier) :

```bash
cd frontend
npm create vite@latest . -- --template react
npm install
npm run dev
```

L'application frontend communiquera avec l'API FastAPI du dossier `backend` via des appels HTTP (JSON).

