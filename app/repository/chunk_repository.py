import json
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.db.models import Chunk


def save_chunks(db: Session, document_id: str, embeddings_doc: dict) -> None:
    for item in embeddings_doc.get("embeddings", []):
        chunk = Chunk(
            chunk_id=item["chunk_id"],
            document_id=document_id,
            chunk_text=item["text"],
            section_name=item.get("section"),
            page_numbers=",".join(str(p) for p in item.get("page_numbers", [])),
            paragraph_numbers=",".join(str(p) for p in item.get("paragraph_numbers", [])),
            legal_references=json.dumps(item.get("legal_references", [])),
            embedding=item["embedding"],
        )
        db.add(chunk)


def search_similar_chunks(db: Session, query_embedding: list[float], top_k: int = 5) -> list[dict]:
    results = db.execute(
        text("""
            SELECT
                c.chunk_id,
                c.chunk_text,
                c.section_name,
                c.page_numbers,
                c.paragraph_numbers,
                c.legal_references,
                d.document_id,
                d.court_name,
                d.case_number,
                d.judge,
                d.original_filename,
                1 - (c.embedding <=> CAST(:embedding AS vector)) AS similarity_score
            FROM chunks c
            JOIN documents d ON c.document_id = d.document_id
            ORDER BY c.embedding <=> CAST(:embedding AS vector)
            LIMIT :top_k
        """),
        {"embedding": str(query_embedding), "top_k": top_k}
    ).fetchall()

    return [
        {
            "chunk_id": row.chunk_id,
            "chunk_text": row.chunk_text,
            "section_name": row.section_name,
            "page_numbers": row.page_numbers,
            "paragraph_numbers": row.paragraph_numbers,
            "legal_references": json.loads(row.legal_references or "[]"),
            "document_id": row.document_id,
            "court_name": row.court_name,
            "case_number": row.case_number,
            "judge": row.judge,
            "original_filename": row.original_filename,
            "similarity_score": round(float(row.similarity_score), 4),
        }
        for row in results
    ]
