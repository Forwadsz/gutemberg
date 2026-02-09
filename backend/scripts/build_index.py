"""
Construit l'index inversé à partir des livres dans data/books/.

Algorithme :
- Parcours de tous les fichiers .txt dans data/books/
- Pour chaque fichier : normalisation (minuscules), tokenisation (mots \w+)
- Construction d'un index : mot -> [(doc_id, nombre_occurrences), ...]
- Sauvegarde dans une base SQLite (data/library.db) pour la recherche rapide.

Usage (depuis backend, avec .venv activé) :
  python scripts/build_index.py
"""

from __future__ import annotations

import re
import sqlite3
from pathlib import Path
from collections import defaultdict


def project_root() -> Path:
    return Path(__file__).resolve().parents[2]


def books_dir() -> Path:
    return project_root() / "data" / "books"


def db_path() -> Path:
    return project_root() / "data" / "library.db"


def tokenize(text: str) -> list[str]:
    """Retourne la liste des mots (minuscules, uniquement lettres/chiffres)."""
    return re.findall(r"\w+", text.lower())


def build_inverted_index(books_path: Path) -> tuple[dict[str, dict[str, int]], dict[str, int]]:
    """
    Parcourt tous les .txt dans books_path, compte les mots par document.
    Retourne (index, word_count_par_doc) où index[term][doc_id] = tf.
    """
    index: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    word_count_per_doc: dict[str, int] = {}

    files = sorted(books_path.glob("*.txt"))
    if not files:
        print(f"Aucun fichier .txt dans {books_path}")
        return {}, {}

    for f in files:
        doc_id = f.stem
        try:
            text = f.read_text(encoding="utf-8", errors="ignore")
        except Exception as e:
            print(f"  Erreur lecture {f}: {e}")
            continue
        tokens = tokenize(text)
        word_count_per_doc[doc_id] = len(tokens)
        for word in tokens:
            index[word][doc_id] += 1
        print(f"  Indexé: {doc_id} ({len(tokens)} mots)")

    return dict(index), word_count_per_doc


def save_index_to_sqlite(
    index: dict[str, dict[str, int]],
    word_count_per_doc: dict[str, int],
    db_path: Path,
) -> None:
    """Écrit l'index et les métadonnées livres dans SQLite."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    conn.execute("DROP TABLE IF EXISTS postings")
    conn.execute("DROP TABLE IF EXISTS books")
    conn.execute("""
        CREATE TABLE books (
            doc_id TEXT PRIMARY KEY,
            word_count INTEGER NOT NULL
        )
    """)
    conn.execute("""
        CREATE TABLE postings (
            term TEXT NOT NULL,
            doc_id TEXT NOT NULL,
            tf INTEGER NOT NULL,
            PRIMARY KEY (term, doc_id),
            FOREIGN KEY (doc_id) REFERENCES books(doc_id)
        )
    """)
    conn.execute("CREATE INDEX idx_postings_term ON postings(term)")

    for doc_id, wc in word_count_per_doc.items():
        conn.execute("INSERT INTO books (doc_id, word_count) VALUES (?, ?)", (doc_id, wc))

    for term, doc_counts in index.items():
        for doc_id, tf in doc_counts.items():
            conn.execute("INSERT INTO postings (term, doc_id, tf) VALUES (?, ?, ?)", (term, doc_id, tf))

    conn.commit()
    conn.close()
    print(f"Base enregistrée: {db_path}")


def main() -> None:
    root = project_root()
    books_path = books_dir()
    path_db = db_path()

    print("=== Construction de l'index inversé ===")
    print(f"Livres: {books_path}")
    print(f"Base:   {path_db}")
    print()

    if not books_path.exists():
        print(f"Le dossier {books_path} n'existe pas. Lance d'abord le scraper.")
        return

    index, word_count_per_doc = build_inverted_index(books_path)
    if not index:
        print("Aucun livre indexé.")
        return

    save_index_to_sqlite(index, word_count_per_doc, path_db)
    print(f"Terminé. {len(word_count_per_doc)} livres, {len(index)} termes.")


if __name__ == "__main__":
    main()
