# Review-to-Ad

Turns customer reviews into ranked insights and channel-ready ad copy, where every line traces back to review IDs.

```
reviews -> dedupe -> theme matching -> ranked insights -> copy (Claude) -> guardrails -> approved | human review
                                                              ^------------- failures fed back (max 3)
```

## Run
```bash
pip install -r requirements.txt
uvicorn app.main:app --reload      # http://localhost:8000
pytest -q
```
Works without an API key (template copy). Set `ANTHROPIC_API_KEY` to generate with Claude.

## Design decisions
- **Guardrails are plain code.** Claims, lengths and cited IDs are checked deterministically, so the model cannot approve itself.
- **Reviews are untrusted input.** The prompt marks them as data; output is still validated.
- **Ranking is explainable.** score = share of reviews mentioning a theme x agreement on polarity.

## Limitations
- Sample reviews are synthetic.
- Theme matching is keyword based and misses paraphrases; embeddings would be the next step.
- Star rating stands in for sentiment, so negations in mid-rated reviews can be misread.
- Guardrails are a small demo list, not legal or ad-platform policy review.

Independent portfolio project. Not affiliated with any company.
