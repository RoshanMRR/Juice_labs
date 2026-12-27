"""Turn raw reviews into ranked, evidence-backed insights."""
import json
import re
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"


def load_themes() -> dict[str, list[str]]:
    return json.loads((DATA / "themes.json").read_text())


def dedupe(reviews: list[dict]) -> list[dict]:
    """Drop copy-pasted reviews so one spammer cannot create a 'trend'."""
    seen, out = set(), []
    for r in reviews:
        key = re.sub(r"\W+", "", r["text"].lower())
        if key and key not in seen:
            seen.add(key)
            out.append(r)
    return out


def themes_in(text: str, themes: dict[str, list[str]]) -> set[str]:
    low = text.lower()
    return {t for t, words in themes.items()
            if any(re.search(rf"\b{re.escape(w)}", low) for w in words)}


def insights(reviews: list[dict], themes: dict[str, list[str]] | None = None,
             min_mentions: int = 2) -> list[dict]:
    themes = themes or load_themes()
    reviews = dedupe(reviews)
    hits: dict[str, list[dict]] = {}
    for r in reviews:
        for t in themes_in(r["text"], themes):
            hits.setdefault(t, []).append(r)

    out = []
    for theme, rs in hits.items():
        if len(rs) < min_mentions:
            continue
        pos = [r for r in rs if r["rating"] >= 4]
        neg = [r for r in rs if r["rating"] <= 2]
        # Star rating is a proxy for polarity (see README limitations).
        if len(pos) >= 0.6 * len(rs):
            kind, side = "strength", pos
        elif len(neg) >= 0.6 * len(rs):
            kind, side = "pain_point", neg
        else:
            kind, side = "mixed", rs
        agreement = max(len(pos), len(neg)) / len(rs)
        out.append({
            "theme": theme, "kind": kind, "mentions": len(rs),
            "share": round(len(rs) / len(reviews), 3),
            "agreement": round(agreement, 2),
            "score": round(len(rs) / len(reviews) * agreement, 4),
            "evidence": [{"id": r["id"], "text": r["text"]} for r in side[:4]],
        })
    return sorted(out, key=lambda i: (-i["score"], i["theme"]))
