from sqlalchemy import Column, String, Integer, Text, ForeignKey, DateTime, func
from sqlalchemy.orm import relationship
from pgvector.sqlalchemy import Vector
from app.db.database import Base

# Without (Base), they would just be normal Python classes—SQLAlchemy wouldn't know they represent database tables 
# and wouldn't create them when Base.metadata.create_all() runs.
class Document(Base):
    __tablename__ = "documents"

    document_id = Column(String, primary_key=True)
    original_filename = Column(String, nullable=False)
    court_name = Column(String, nullable=True)
    case_number = Column(String, nullable=True)
    judge = Column(String, nullable=True)
    file_type = Column(String, nullable=False)
    file_hash = Column(String, nullable=False, unique=True)
    ingestion_status = Column(String, nullable=False)
    created_at = Column(DateTime, server_default=func.now())

    # Two-way Python link between Document (Parent) and Chunk (Child):
    # - back_populates="document": Lets you access all chunks via 'doc.chunks' and syncs both sides automatically.
    # - cascade="all, delete-orphan": If a Document is deleted (or a chunk is removed from 'doc.chunks'),
    #   SQLAlchemy automatically deletes those child Chunk rows from PostgreSQL so no orphan embeddings remain.
    chunks = relationship("Chunk", back_populates="document", cascade="all, delete-orphan")


class Chunk(Base):
    __tablename__ = "chunks"

    chunk_id = Column(String, primary_key=True)
    document_id = Column(String, ForeignKey("documents.document_id"), nullable=False)
    chunk_text = Column(Text, nullable=False)
    section_name = Column(String, nullable=True)
    page_numbers = Column(String, nullable=True)   # stored as comma-separated
    paragraph_numbers = Column(String, nullable=True)
    legal_references = Column(Text, nullable=True)
    embedding = Column(Vector(384), nullable=True)

    # Reverse link back to the Parent Document:
    # - back_populates="chunks": Lets you read parent metadata directly from a retrieved chunk
    #   (e.g., 'chunk.document.court_name' or 'chunk.document.original_filename') without writing a manual JOIN.
    document = relationship("Document", back_populates="chunks")
