def count_words(text: str) -> int:
    return len(text.split())


def split_into_chunks(text: str, chunk_size: int, overlap: int) -> list[str]:
    words = text.split()
    if not words:
        return []

    chunks = []
    step = chunk_size - overlap
    start = 0

    while start < len(words):
        end = min(start + chunk_size, len(words))
        chunks.append(" ".join(words[start:end]))
        if end == len(words):
            break
        start += step

    return chunks


def merge_legal_references(paragraphs: list[dict]) -> list[str]:
    seen = set()
    merged = []
    for para in paragraphs:
        for ref in para.get("legal_references", []):
            if ref not in seen:
                seen.add(ref)
                merged.append(ref)
    return merged


def build_word_map(paragraphs: list[dict]) -> list[dict]:
    # Maps each word index in the combined text to its source paragraph
    word_map = []
    for para in paragraphs:
        text = para.get("text", "").strip()
        if not text:
            continue
        word_count = len(text.split())
        for _ in range(word_count):
            word_map.append({
                "paragraph_number": para.get("paragraph_number"),
                "page_number": para.get("page_number"),
            })
    return word_map


def extract_chunk_provenance(word_map: list[dict], start: int, end: int) -> tuple[list, list]:
    slice_ = word_map[start:end]
    para_numbers = []
    page_numbers = []
    seen_para = set()
    seen_page = set()
    for entry in slice_:
        p = entry["paragraph_number"]
        pg = entry["page_number"]
        if p is not None and p not in seen_para:
            seen_para.add(p)
            para_numbers.append(p)
        if pg is not None and pg not in seen_page:
            seen_page.add(pg)
            page_numbers.append(pg)
    return para_numbers, page_numbers
