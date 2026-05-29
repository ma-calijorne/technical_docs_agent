from typing import Any, Dict

from fastapi import FastAPI, HTTPException

from db import search_chunks
from schemas import SearchRequest

app = FastAPI(
    title="Technical Document Retrieval API",
    description="RAG retrieval service for technical document assistant.",
    version="0.1.0",
)


@app.get("/health")
def healthcheck() -> Dict[str, str]:
    return {"status": "healthy"}


@app.post("/search")
def search_documents(request: SearchRequest) -> Dict[str, Any]:
    try:
        results = search_chunks(
            query=request.query,
            filters=request.filters.model_dump(exclude_none=True),
            top_k=request.top_k,
        )
        return {
            "status": "ok",
            "query": request.query,
            "results": results,
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
