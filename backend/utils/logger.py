import json
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from db.models import AuditLog


async def log_action(
    db: AsyncSession,
    user_id: int,
    username: str,
    action: str,
    status: str,
    resource: str = None,
    resource_type: str = None,
    query_text: str = None,
    response_summary: str = None,
    ip_address: str = None,
    metadata: dict = None
):
    log = AuditLog(
        user_id=user_id,
        username=username,
        action=action,
        resource=resource,
        resource_type=resource_type,
        query_text=query_text,
        response_summary=response_summary,
        status=status,
        ip_address=ip_address,
        extra_metadata=json.dumps(metadata) if metadata else None,
        created_at=datetime.utcnow()
    )
    db.add(log)
    await db.commit()
