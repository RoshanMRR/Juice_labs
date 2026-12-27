import json

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

from .generate import claude_llm, generate
from .signals import DATA, insights

app = FastAPI(title="Review-to-Ad")


class Review(BaseModel):
    id: str = Field(max_length=40)
    rating: int = Field(ge=1, le=5)
    text: str = Field(max_length=2000)


class Request(BaseModel):
    brand: str = Field("Glowleaf SPF 50", max_length=80)
    reviews: list[Review] | None = Field(None, max_length=2000)
    top: int = Field(3, ge=1, le=7)


@app.post("/campaign")
def campaign(req: Request):
    reviews = ([r.model_dump() for r in req.reviews] if req.reviews is not None
               else json.loads((DATA / "reviews.json").read_text()))
    found = insights(reviews)[: req.top]
    llm = claude_llm()
    return {"insights": found, "ads": [generate(req.brand, i, llm) for i in found]}


@app.get("/", response_class=HTMLResponse)
def home():
    return """<!doctype html><meta name=viewport content="width=device-width">
<title>Review-to-Ad</title><body style="font-family:system-ui;max-width:720px;margin:auto;padding:16px">
<h1>Review-to-Ad</h1><p>Sample data is synthetic.</p>
<button id=go>Run on sample reviews</button><pre id=out style="white-space:pre-wrap"></pre>
<script>go.onclick=async()=>{out.textContent='Working...';
const r=await fetch('/campaign',{method:'POST',headers:{'content-type':'application/json'},body:'{}'});
out.textContent=JSON.stringify(await r.json(),null,2)}</script>"""
