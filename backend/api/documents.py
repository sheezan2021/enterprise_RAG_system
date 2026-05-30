import os
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from db.database import get_db
from db.models import User, Document, DocumentAccess
from auth.jwt_handler import get_current_user
from ingestion.pdf_loader import load_pdf_text
from ingestion.csv_loader import load_csv_data
from ingestion.json_loader import load_json_data
from ingestion.chunker import chunk_documents
from vectorstore.chroma_store import add_documents, delete_by_source
from utils.logger import log_action

router = APIRouter()

DATASETS_DIR = os.getenv("DATASETS_DIR", "../datasets")


@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    department: str = Form(...),
    access_level: str = Form("department"),
    description: str = Form(""),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    # Save file
    ext = file.filename.split(".")[-1].lower()
    if ext not in ["pdf", "csv", "json", "txt"]:
        raise HTTPException(status_code=400, detail="Unsupported file type")
    upload_dir = os.path.join(DATASETS_DIR, ext if ext != "txt" else "pdfs")
    os.makedirs(upload_dir, exist_ok=True)
    file_path = os.path.join(upload_dir, file.filename)
    content = await file.read()
    with open(file_path, "wb") as f:
        f.write(content)
    # Create document record
    doc = Document(
        filename=file.filename,
        original_filename=file.filename,
        doc_type=ext,
        department=department,
        access_level=access_level,
        description=description,
        file_size=len(content),
        ingested_by=user.id,
        status="processing"
    )
    db.add(doc)
    await db.flush()
    # Ingest and index
    try:
        chunk_count = await ingest_file(file_path, ext, department, access_level, doc.id)
        doc.chunk_count = chunk_count
        doc.status = "indexed"
    except Exception as e:
        doc.status = "failed"
        await db.commit()
        raise HTTPException(status_code=500, detail=f"Ingestion failed: {str(e)}")
    await db.commit()
    await log_action(
        db=db, user_id=user.id, username=user.username,
        action="document_upload", status="allowed",
        resource=file.filename, resource_type=ext,
        metadata={"department": department, "chunks": chunk_count}
    )
    return {"message": "Document uploaded and indexed", "document_id": doc.id, "chunks": chunk_count}


@router.post("/ingest-all")
async def ingest_all_datasets(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Ingest all synthetic datasets from the datasets directory"""
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    results = []
    # Document-to-department mapping
    file_mapping = {
        "pdfs": {
            "employee_handbook_2024.txt": {"department": "HR", "access_level": "department"},
            "engineering_deployment_guide.txt": {"department": "Engineering", "access_level": "department"},
            "q2_finance_report.txt": {"department": "Finance", "access_level": "department"},
            "compliance_audit_2024.txt": {"department": "Compliance", "access_level": "restricted"},
            "company_wide_memo.txt": {"department": "General", "access_level": "public"},
        },
        "csv": {
            "employees.csv": {"department": "HR", "access_level": "department"},
            "salary_records.csv": {"department": "HR", "access_level": "restricted"},
            "invoices.csv": {"department": "Finance", "access_level": "department"},
            "deployment_metrics.csv": {"department": "Engineering", "access_level": "department"},
        },
        "json": {
            "system_alerts.json": {"department": "Engineering", "access_level": "department"},
            "audit_trail.json": {"department": "Compliance", "access_level": "restricted"},
            "deployment_logs.json": {"department": "Engineering", "access_level": "department"},
        }
    }
    total_chunks = 0
    for folder, files in file_mapping.items():
        for filename, meta in files.items():
            file_path = os.path.join(DATASETS_DIR, folder, filename)
            if not os.path.exists(file_path):
                results.append({"file": filename, "status": "not_found"})
                continue
            try:
                ext = filename.split(".")[-1]
                doc_type = "pdf" if ext == "txt" else ext
                chunks = await ingest_file(
                    file_path, ext,
                    meta["department"],
                    meta["access_level"],
                    doc_id=None
                )
                total_chunks += chunks
                results.append({"file": filename, "status": "indexed", "chunks": chunks})
            except Exception as e:
                results.append({"file": filename, "status": "failed", "error": str(e)})
    await log_action(
        db=db, user_id=user.id, username=user.username,
        action="bulk_ingest", status="allowed",
        metadata={"total_chunks": total_chunks, "files": len(results)}
    )
    return {"message": "Ingestion complete", "total_chunks": total_chunks, "details": results}


async def ingest_file(
    file_path: str,
    file_ext: str,
    department: str,
    access_level: str,
    doc_id: int = None
) -> int:
    """Ingest a single file into the vector store"""
    filename = os.path.basename(file_path)
    # Delete existing chunks for this file
    delete_by_source(filename)
    # Load based on file type
    if file_ext in ["txt", "pdf"]:
        raw_chunks = load_pdf_text(file_path)
    elif file_ext == "csv":
        raw_chunks = load_csv_data(file_path)
    elif file_ext == "json":
        raw_chunks = load_json_data(file_path)
    else:
        raise ValueError(f"Unsupported file type: {file_ext}")
    if not raw_chunks:
        return 0
    # Further chunk if needed
    chunked = chunk_documents(raw_chunks, chunk_size=512, chunk_overlap=50)
    # Prepare for vector store
    texts = [c["content"] for c in chunked]
    metadatas = [
        {
            "source": filename,
            "department": department,
            "access_level": access_level,
            "page": c.get("page", 0),
            "chunk_index": c.get("chunk_index", 0),
            "doc_type": file_ext if file_ext != "txt" else "pdf",
            "doc_id": doc_id or 0
        }
        for c in chunked
    ]
    # Add to vector store
    count = add_documents(texts, metadatas)
    return count


@router.delete("/{doc_id}")
async def delete_document(
    doc_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    result = await db.execute(select(Document).where(Document.id == doc_id))
    doc = result.scalars().first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    # Delete from vector store
    deleted = delete_by_source(doc.filename)
    # Delete from database
    await db.delete(doc)
    await db.commit()
    return {"message": "Document deleted", "vectors_removed": deleted}
