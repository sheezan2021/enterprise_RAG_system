from sqlalchemy import Column, Integer, String, Boolean, Float, Text, DateTime, ForeignKey
from sqlalchemy.orm import DeclarativeBase, relationship
from datetime import datetime


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(100), nullable=False)
    department = Column(String(50), nullable=False)
    role = Column(String(20), nullable=False, default="viewer")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    chat_history = relationship("ChatHistory", back_populates="user")
    audit_logs = relationship("AuditLog", back_populates="user")


class Role(Base):
    __tablename__ = "roles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(20), unique=True, nullable=False)
    description = Column(Text)
    permissions = Column(Text, nullable=False)


class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, autoincrement=True)
    filename = Column(String(255), nullable=False)
    original_filename = Column(String(255), nullable=False)
    doc_type = Column(String(20), nullable=False)
    department = Column(String(50), nullable=False)
    access_level = Column(String(20), nullable=False, default="department")
    description = Column(Text)
    chunk_count = Column(Integer, default=0)
    file_size = Column(Integer)
    ingested_at = Column(DateTime, default=datetime.utcnow)
    ingested_by = Column(Integer, ForeignKey("users.id"))
    status = Column(String(20), default="pending")

    access_rules = relationship("DocumentAccess", back_populates="document", cascade="all, delete-orphan")


class DocumentAccess(Base):
    __tablename__ = "document_access"

    id = Column(Integer, primary_key=True, autoincrement=True)
    document_id = Column(Integer, ForeignKey("documents.id", ondelete="CASCADE"))
    role_name = Column(String(20), nullable=False)
    permission_level = Column(String(20), nullable=False, default="read")
    granted_at = Column(DateTime, default=datetime.utcnow)
    granted_by = Column(Integer, ForeignKey("users.id"))

    document = relationship("Document", back_populates="access_rules")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    username = Column(String(50))
    action = Column(String(50), nullable=False)
    resource = Column(String(255))
    resource_type = Column(String(20))
    query_text = Column(Text)
    response_summary = Column(Text)
    status = Column(String(20), nullable=False)
    ip_address = Column(String(45))
    extra_metadata = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="audit_logs")


class ChatHistory(Base):
    __tablename__ = "chat_history"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    session_id = Column(String(36))
    query = Column(Text, nullable=False)
    response = Column(Text, nullable=False)
    sources = Column(Text)
    confidence_score = Column(Float)
    retrieval_time_ms = Column(Integer)
    generation_time_ms = Column(Integer)
    total_chunks_retrieved = Column(Integer)
    model_used = Column(String(50))
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="chat_history")
