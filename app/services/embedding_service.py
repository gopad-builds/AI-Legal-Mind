import json
import logging
from pathlib import Path

from app.utils.embedding_utils import generate_embeddings_batch, MODEL_NAME

logger = logging.getLogger(__name__)
STORAGE_PATH = Path("app/storage")


def embed_and_save(document_id: str, chunks_doc: dict) -> dict:
    chunks = chunks_doc.get("chunks", [])

    if not chunks:
        logger.warning("No chunks to embed for document %s", document_id)
        return {"document_id": document_id, "model": MODEL_NAME, "total_chunks": 0, "embeddings": []}

    texts = [c["text"] for c in chunks]
    logger.info("Generating embeddings for %d chunks — document %s", len(texts), document_id)

    vectors = generate_embeddings_batch(texts)

    embeddings = [
        {
            "chunk_id": chunk["chunk_id"],
            "embedding": vector,
            "text": chunk["text"],
            "section": chunk.get("section", ""),
            "page_numbers": chunk.get("page_numbers", []),
            "paragraph_numbers": chunk.get("paragraph_numbers", []),
            "legal_references": chunk.get("legal_references", []),
        }
        for chunk, vector in zip(chunks, vectors)
    ]

    result = {
        "document_id": document_id,
        "model": MODEL_NAME,
        "total_chunks": len(embeddings),
        "embeddings": embeddings,
    }

    STORAGE_PATH.mkdir(parents=True, exist_ok=True)
    output_path = STORAGE_PATH / f"{document_id}_embeddings.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)

    logger.info("Embeddings saved for document %s — %d vectors", document_id, len(embeddings))
    return result
