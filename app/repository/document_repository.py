from sqlalchemy.orm import Session
from app.db.models import Document


def save_document(db: Session, document_data: dict) -> Document:
    """Create a Document ORM record from metadata and stage it in the database session."""
    doc = Document(
        # Required fields (raises KeyError if missing)
        document_id=document_data["document_id"],
        original_filename=document_data["original_filename"],
        file_type=document_data["file_type"],
        file_hash=document_data["file_hash"],
        ingestion_status=document_data["status"],

        # Optional legal metadata fields (safely default to None / SQL NULL if absent)
        court_name=document_data.get("court_name"),
        case_number=document_data.get("case_number"),
        judge=document_data.get("judge"),
    )

    # Stage the new document in the session (note: caller must call db.commit() to save permanently in DB)
    db.add(doc)
    return doc


def get_document(db: Session, document_id: str) -> Document | None:
    """Fetch a single document by its primary key ID, or return None if not found."""
    return db.query(Document).filter(Document.document_id == document_id).first()


def document_exists_by_hash(db: Session, file_hash: str) -> Document | None:
    """Check if a file with the same SHA-256 hash already exists to prevent duplicate uploads."""
    return db.query(Document).filter(Document.file_hash == file_hash).first()
