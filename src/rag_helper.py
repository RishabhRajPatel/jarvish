
from __future__ import annotations
from pathlib import Path

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
except Exception:
    TfidfVectorizer = None

def load_docs(doc_dir: str = "docs") -> list[tuple[str, str]]:
    base = Path(doc_dir)
    docs = []
    if not base.exists():
        return docs
    for p in base.glob("**/*.txt"):
        try:
            docs.append((str(p), p.read_text(encoding="utf-8", errors="ignore")))
        except Exception:
            continue
    return docs

def search(query: str, k: int = 3, doc_dir: str = "docs") -> list[tuple[str, float, str]]:
    if TfidfVectorizer is None:
        return []
    docs = load_docs(doc_dir)
    if not docs:
        return []
    paths, texts = zip(*docs)
    vect = TfidfVectorizer(stop_words='english')
    X = vect.fit_transform(texts)
    qv = vect.transform([query])
    sims = cosine_similarity(qv, X).ravel()
    idxs = sims.argsort()[::-1][:k]
    return [(paths[i], float(sims[i]), texts[i][:400]) for i in idxs]
