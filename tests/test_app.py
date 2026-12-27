from fastapi.testclient import TestClient

from app.generate import generate, template
from app.guardrails import check
from app.main import app
from app.signals import dedupe, insights


def test_dedupe_removes_copy_paste():
    rows = [{"id": "a", "rating": 5, "text": "Great!"}, {"id": "b", "rating": 5, "text": "great"}]
    assert len(dedupe(rows)) == 1


def test_insights_are_ranked_and_cited():
    r = TestClient(app).post("/campaign", json={}).json()
    scores = [i["score"] for i in r["insights"]]
    assert scores == sorted(scores, reverse=True)
    assert all(i["evidence"] for i in r["insights"])
    assert all(a["status"] == "approved_by_checks" for a in r["ads"])


INSIGHT = {"theme": "texture", "kind": "strength", "mentions": 2,
           "evidence": [{"id": "R1", "text": "light"}]}


def test_guardrails_block_claims_and_fake_evidence():
    bad = template("X", INSIGHT) | {"meta_headline": "Guaranteed best", "evidence_ids": ["R999"]}
    problems = " ".join(check(bad, INSIGHT))
    assert "guarantee" in problems and "superlative" in problems and "R999" in problems


def test_failed_copy_is_retried_then_escalated():
    prompts = []

    def stubborn(prompt):
        prompts.append(prompt)
        return "not json"
    result = generate("X", INSIGHT, stubborn)
    assert result["status"] == "needs_human_review" and len(prompts) == 3


def test_empty_reviews():
    assert insights([]) == []


def test_split_opinion_is_not_called_a_strength():
    rows = [{"id": str(i), "rating": n, "text": f"price note {i}"} for i, n in enumerate([5, 4, 2, 3])]
    assert insights(rows)[0]["kind"] == "mixed"
