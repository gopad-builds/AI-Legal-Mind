import json
import logging
from pathlib import Path

from app.utils.chunking_utils import (
    count_words,
    split_into_chunks,
    merge_legal_references,
    build_word_map,
    extract_chunk_provenance,
)

logger = logging.getLogger(__name__)

STORAGE_PATH = Path("app/storage")
DEFAULT_CHUNK_SIZE = 500
DEFAULT_OVERLAP = 50


def _chunk_section(
    section: dict,
    document_id: str,
    chunk_size: int,
    overlap: int,
    chunk_counter: list[int],  # mutable counter passed by reference
) -> list[dict]:
    paragraphs = [p for p in section.get("content", []) if p.get("text", "").strip()]
    if not paragraphs:
        return []

    section_heading = section.get("heading", "UNCLASSIFIED")
    combined_text = " ".join(p["text"].strip() for p in paragraphs)
    word_map = build_word_map(paragraphs)
    all_legal_refs = merge_legal_references(paragraphs)

    words = combined_text.split()
    step = chunk_size - overlap
    chunks = []
    start = 0

    while start < len(words):
        end = min(start + chunk_size, len(words))
        chunk_text = " ".join(words[start:end])
        para_numbers, page_numbers = extract_chunk_provenance(word_map, start, end)

        # Legal references relevant to this chunk's word range
        chunk_refs = []
        seen = set()
        for para in paragraphs:
            para_text_words = para.get("text", "").split()
            for ref in para.get("legal_references", []):
                if ref not in seen and any(w in chunk_text for w in ref.split()):
                    seen.add(ref)
                    chunk_refs.append(ref)

        chunk_counter[0] += 1
        chunks.append({
            "chunk_id": f"{document_id}_CHUNK_{chunk_counter[0]}",
            "text": chunk_text,
            "word_count": count_words(chunk_text),
            "section": section_heading,
            "paragraph_numbers": para_numbers,
            "page_numbers": page_numbers,
            "legal_references": chunk_refs,
        })

        if end == len(words):
            break
        start += step

    return chunks


def chunk_document(
    segmented_doc: dict,
    document_id: str,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    overlap: int = DEFAULT_OVERLAP,
) -> dict:
    sections = segmented_doc.get("sections", [])
    all_chunks = []
    chunk_counter = [0]  # list so _chunk_section can mutate it

    for section in sections:
        section_chunks = _chunk_section(section, document_id, chunk_size, overlap, chunk_counter)
        all_chunks.extend(section_chunks)

    return {
        "document_id": document_id,
        "total_chunks": len(all_chunks),
        "chunk_size": chunk_size,
        "overlap": overlap,
        "chunks": all_chunks,
    }


def chunk_and_save(
    document_id: str,
    segmented_doc: dict,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    overlap: int = DEFAULT_OVERLAP,
) -> dict:
    result = chunk_document(segmented_doc, document_id, chunk_size, overlap)
    output_path = STORAGE_PATH / f"{document_id}_chunks.json"
    STORAGE_PATH.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    logger.info("Chunks saved for document %s — %d chunks", document_id, result["total_chunks"])
    return result
