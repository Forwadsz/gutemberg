"""
Petit scrapper pour construire une bibliothèque locale à partir de Project Gutenberg.

Objectif par rapport à l'énoncé :
- Télécharger des livres texte.
- Ne garder que ceux avec au moins `MIN_WORDS` mots (>= 10 000).
- Les stocker dans `data/books/` à la racine du projet.

ATTENTION : vérifie toujours les conditions d'utilisation de Project Gutenberg
avant de lancer un téléchargement massif.
"""

from __future__ import annotations

import re
import time
from pathlib import Path
from typing import Iterable, Optional

import requests


MIN_WORDS = 10_000
SLEEP_BETWEEN_REQUESTS = 1.5  # pour éviter de surcharger le site


def project_root() -> Path:
    return Path(__file__).resolve().parents[2]


def books_dir() -> Path:
    root = project_root()
    dst = root / "data" / "books"
    dst.mkdir(parents=True, exist_ok=True)
    return dst


def gutenberg_text_urls(book_id: int) -> list[str]:
    """
    Quelques patterns d'URL classiques pour les fichiers texte Gutenberg.
    On essaiera ces variantes dans l'ordre.
    """
    base = f"https://www.gutenberg.org/cache/epub/{book_id}"
    candidates = [
        f"{base}/pg{book_id}.txt",
        f"{base}/pg{book_id}.txt.utf8",
        f"{base}/pg{book_id}.txt.utf-8",
        f"{base}/{book_id}.txt",
    ]
    return candidates


def fetch_book_text(book_id: int, timeout: float = 15.0) -> Optional[str]:
    """
    Tente de télécharger le texte brut pour un identifiant Gutenberg donné.
    Retourne le texte ou None si échec.
    """
    for url in gutenberg_text_urls(book_id):
        try:
            print(f"  -> Tentative {url}")
            resp = requests.get(url, timeout=timeout)
            if resp.status_code == 200 and "text" in resp.headers.get(
                "Content-Type", ""
            ):
                return resp.text
        except requests.RequestException as exc:
            print(f"     Erreur réseau sur {url}: {exc}")
    return None


def strip_gutenberg_boilerplate(text: str) -> str:
    """
    Supprime grossièrement les en-têtes / pieds de page Gutenberg pour ne garder
    que le contenu principal. Ce n'est pas parfait mais suffisant pour compter
    les mots et faire de la recherche.
    """
    # Marqueurs assez standard dans les fichiers Gutenberg
    start_pattern = re.compile(r"\*\*\*\s*START OF (THIS|THE) PROJECT GUTENBERG", re.I)
    end_pattern = re.compile(r"\*\*\*\s*END OF (THIS|THE) PROJECT GUTENBERG", re.I)

    start_match = start_pattern.search(text)
    end_match = end_pattern.search(text)

    if start_match:
        text = text[start_match.end() :]
    if end_match:
        text = text[: end_match.start()]

    return text.strip()


def count_words(text: str) -> int:
    # Découpe très simple sur les espaces
    tokens = re.findall(r"\w+", text)
    return len(tokens)


def save_book(book_id: int, text: str) -> Path:
    dst = books_dir() / f"{book_id}.txt"
    dst.write_text(text, encoding="utf-8")
    return dst


def ids_range(start: int, stop: int) -> Iterable[int]:
    """
    Génère simplement une plage d'identifiants [start, stop], bornes incluses.
    À adapter selon la stratégie choisie (liste fixe d'IDs, fichier CSV, etc.).
    """
    return range(start, stop + 1)


def main() -> None:
    print("=== Construction de la bibliothèque locale depuis Project Gutenberg ===")
    print(f"Racine projet : {project_root()}")
    print(f"Dossier de destination : {books_dir()}")
    print(f"Seuil minimal de mots : {MIN_WORDS}")
    print()

    # Plage d'IDs Gutenberg : beaucoup sont vides ou trop courts, donc on va large.
    # On s'arrête dès qu'on a au moins 1664 livres (énoncé).
    TARGET_COUNT = 1664
    dest_dir = books_dir()
    existing = list(dest_dir.glob("*.txt"))
    kept = len(existing)
    print(f"Déjà présents : {kept} livre(s). Objectif : {TARGET_COUNT}.")
    print()
    to_download = list(ids_range(1, 12000))

    for book_id in to_download:
        if kept >= TARGET_COUNT:
            print(f"Objectif atteint ({TARGET_COUNT} livres). Arrêt.")
            break
        if (dest_dir / f"{book_id}.txt").exists():
            continue
        print(f"Téléchargement du livre #{book_id} ...")
        raw = fetch_book_text(book_id)
        if not raw:
            print("  -> échec, pas de texte trouvé.")
            time.sleep(SLEEP_BETWEEN_REQUESTS)
            continue

        cleaned = strip_gutenberg_boilerplate(raw)
        n_words = count_words(cleaned)
        print(f"  -> {n_words} mots après nettoyage.")

        if n_words < MIN_WORDS:
            print("  -> ignoré (trop court).")
            time.sleep(SLEEP_BETWEEN_REQUESTS)
            continue

        path = save_book(book_id, cleaned)
        kept += 1
        print(f"  -> sauvegardé dans {path}")

        time.sleep(SLEEP_BETWEEN_REQUESTS)

    print()
    print(f"Terminé. Livres conservés : {kept}")


if __name__ == "__main__":
    main()

