import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func
from pydantic import BaseModel
from db.database import get_db
from db.models import User, Document, AuditLog, ChatHistory, Role
from auth.jwt_handler import get_current_user
from vectorstore.chroma_store import get_collection_stats

router = APIRouter()


class UpdateRoleRequest(BaseModel):
    role: str


@router.get("/users")
async def list_users(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    result = await db.execute(select(User).order_by(User.created_at))
    users = result.scalars().all()
    return [
        {
            "id": u.id,
            "username": u.username,
            "email": u.email,
            "full_name": u.full_name,
            "department": u.department,
            "role": u.role,
            "is_active": u.is_active,
            "created_at": u.created_at.isoformat() if u.created_at else None
        }
        for u in users
    ]


@router.put("/users/{user_id}/role")
async def update_user_role(
    user_id: int,
    request: UpdateRoleRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    result = await db.execute(select(User).where(User.id == user_id))
    target_user = result.scalars().first()
    if not target_user:
        raise HTTPException(status_code=404, detail="User not found")
    valid_roles = ["admin", "hr", "finance", "engineering", "compliance", "viewer"]
    if request.role not in valid_roles:
        raise HTTPException(status_code=400, detail=f"Invalid role. Must be one of: {', '.join(valid_roles)}")
    target_user.role = request.role
    await db.commit()
    return {"message": f"Role updated to {request.role}", "user_id": user_id}


@router.get("/audit-logs")
async def get_audit_logs(
    limit: int = 100,
    action: str = None,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    if user.role not in ["admin", "compliance"]:
        raise HTTPException(status_code=403, detail="Admin or Compliance access required")
    query = select(AuditLog).order_by(desc(AuditLog.created_at)).limit(limit)
    if action:
        query = query.where(AuditLog.action == action)
    result = await db.execute(query)
    logs = result.scalars().all()
    return [
        {
            "id": l.id,
            "username": l.username,
            "action": l.action,
            "resource": l.resource,
            "resource_type": l.resource_type,
            "query_text": l.query_text,
            "status": l.status,
            "metadata": json.loads(l.extra_metadata) if l.extra_metadata else None,
            "created_at": l.created_at.isoformat() if l.created_at else None
        }
        for l in logs
    ]


@router.get("/documents")
async def list_documents(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    result = await db.execute(select(Document).order_by(Document.ingested_at))
    docs = result.scalars().all()
    return [
        {
            "id": d.id,
            "filename": d.filename,
            "original_filename": d.original_filename,
            "doc_type": d.doc_type,
            "department": d.department,
            "access_level": d.access_level,
            "description": d.description,
            "chunk_count": d.chunk_count,
            "status": d.status,
            "ingested_at": d.ingested_at.isoformat() if d.ingested_at else None
        }
        for d in docs
    ]


@router.get("/stats")
async def get_system_stats(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    # Get counts
    user_count = await db.execute(select(func.count(User.id)))
    doc_count = await db.execute(select(func.count(Document.id)))
    query_count = await db.execute(select(func.count(ChatHistory.id)))
    audit_count = await db.execute(select(func.count(AuditLog.id)))
    # Vector store stats
    try:
        vector_stats = get_collection_stats()
    except Exception:
        vector_stats = {"total_chunks": 0}
    return {
        "total_users": user_count.scalar() or 0,
        "total_documents": doc_count.scalar() or 0,
        "total_queries": query_count.scalar() or 0,
        "total_audit_logs": audit_count.scalar() or 0,
        "vector_store": vector_stats
    }


@router.get("/roles")
async def list_roles(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    result = await db.execute(select(Role))
    roles = result.scalars().all()
    return [
        {
            "id": r.id,
            "name": r.name,
            "description": r.description,
            "permissions": json.loads(r.permissions) if r.permissions else []
        }
        for r in roles
    ]
