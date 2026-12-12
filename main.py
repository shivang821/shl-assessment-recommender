from fastapi import FastAPI

from recommender.catalog import load_catalog
from recommender.conversation import answer
from recommender.schemas import ChatRequest, ChatResponse

app = FastAPI(title="SHL Assessment Recommender")
catalog = load_catalog()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    return answer(request.messages, catalog)
