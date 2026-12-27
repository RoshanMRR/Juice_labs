"""Deterministic brand-safety checks. An LLM never gets to approve its own copy."""
import re

LIMITS = {"meta_headline": 40, "meta_primary": 125, "video_hook": 90, "pdp_bullet": 150}
BANNED = {
    r"\bcures?\b": "medical claim",
    r"\bguarantee[ds]?\b": "guarantee",
    r"100\s?%": "absolute claim",
    r"\bclinically (proven|tested)\b": "unverified clinical claim",
    r"\b(best|#1|number one)\b": "unverified superlative",
    r"\bno side[- ]effects\b": "safety claim",
}


def check(copy: dict, insight: dict) -> list[str]:
    problems = []
    for field, limit in LIMITS.items():
        text = copy.get(field)
        if not isinstance(text, str) or not text.strip():
            problems.append(f"{field}: missing")
            continue
        if len(text) > limit:
            problems.append(f"{field}: {len(text)} chars, limit {limit}")
        for pattern, why in BANNED.items():
            if re.search(pattern, text, re.I):
                problems.append(f"{field}: {why}")
    ids = copy.get("evidence_ids")
    allowed = {e["id"] for e in insight["evidence"]}
    if not isinstance(ids, list) or not ids or not all(isinstance(i, str) for i in ids):
        problems.append("evidence_ids: at least one review id is required")
    elif set(ids) - allowed:
        problems.append(f"evidence_ids: not in evidence: {sorted(set(ids) - allowed)}")
    return problems
