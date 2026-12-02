from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.services.retrieval_service import retrieve_similar_chunks
from app.schemas.retriever import SearchRequest, SearchResponse

retrieval_router = APIRouter()


@retrieval_router.post("/retrieval/search", response_model=SearchResponse)
def search(request: SearchRequest, db: Session = Depends(get_db)):
    results = retrieve_similar_chunks(db, request.query, request.top_k)
    return SearchResponse(query=request.query, results=results)
