from sqlalchemy.orm import Session
from app.utils.embedding_utils import generate_embedding
from app.repository.chunk_repository import search_similar_chunks


def retrieve_similar_chunks(db: Session, query: str, top_k: int = 5) -> list[dict]:
    query_embedding = generate_embedding(query)
    return search_similar_chunks(db, query_embedding, top_k)
