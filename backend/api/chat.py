import json
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from pydantic import BaseModel
from db.database import get_db
from db.models import User, ChatHistory
from auth.jwt_handler import get_current_user
from rag.orchestrator import process_query
from utils.logger import log_action
import uuid

router = APIRouter()


class QueryRequest(BaseModel):
    query: str
    session_id: str = None
    top_k: int = 5


@router.post("/query")
async def chat_query(
    request: QueryRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    session_id = request.session_id or str(uuid.uuid4())
    # Process through RAG pipeline
    result = await process_query(
        query=request.query,
        user_role=user.role,
        user_department=user.department,
        top_k=request.top_k
    )
    # Log the action
    status = "denied" if result.get("access_denied") else "allowed"
    await log_action(
        db=db,
        user_id=user.id,
        username=user.username,
        action="chat_query",
        status=status,
        resource=", ".join(result.get("target_departments", [])),
        resource_type="query",
        query_text=request.query,
        response_summary=result["response"][:200],
        metadata={
            "confidence": result["confidence_score"],
            "chunks_retrieved": result["total_chunks"],
            "denied_departments": result.get("denied_departments", [])
        }
    )
    # Save chat history
    chat = ChatHistory(
        user_id=user.id,
        session_id=session_id,
        query=request.query,
        response=result["response"],
        sources=json.dumps(result["sources"]),
        confidence_score=result["confidence_score"],
        retrieval_time_ms=result["retrieval_time_ms"],
        generation_time_ms=result["generation_time_ms"],
        total_chunks_retrieved=result["total_chunks"],
        model_used="gemini-1.5-flash"
    )
    db.add(chat)
    await db.commit()
    return {
        "session_id": session_id,
        "response": result["response"],
        "sources": result["sources"],
        "confidence_score": result["confidence_score"],
        "retrieval_time_ms": result["retrieval_time_ms"],
        "generation_time_ms": result["generation_time_ms"],
        "total_time_ms": result.get("total_time_ms", 0),
        "access_denied": result.get("access_denied", False),
        "denied_departments": result.get("denied_departments", [])
    }


@router.get("/history")
async def get_chat_history(
    limit: int = 50,
    session_id: str = None,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    query = select(ChatHistory).where(
        ChatHistory.user_id == user.id
    ).order_by(desc(ChatHistory.created_at)).limit(limit)
    if session_id:
        query = query.where(ChatHistory.session_id == session_id)
    result = await db.execute(query)
    chats = result.scalars().all()
    return [
        {
            "id": c.id,
            "session_id": c.session_id,
            "query": c.query,
            "response": c.response,
            "sources": json.loads(c.sources) if c.sources else [],
            "confidence_score": c.confidence_score,
            "retrieval_time_ms": c.retrieval_time_ms,
            "created_at": c.created_at.isoformat() if c.created_at else None
        }
        for c in chats
    ]
