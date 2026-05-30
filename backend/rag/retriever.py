from vectorstore.chroma_store import search
from auth.rbac import get_allowed_departments


def hybrid_retrieve(
    query: str,
    user_role: str,
    target_departments: list[str] = None,
    top_k: int = 5
) -> list[dict]:
    """Perform hybrid retrieval with RBAC filtering"""
    allowed_departments = get_allowed_departments(user_role)
    # Build ChromaDB filter
    if target_departments:
        # Intersect target departments with allowed departments
        filtered_depts = [d for d in target_departments if d in allowed_departments]
        if not filtered_depts:
            filtered_depts = allowed_departments
    else:
        filtered_depts = allowed_departments
    where_filter = {"department": {"$in": filtered_depts}}
    # Vector search with RBAC filter
    results = search(
        query=query,
        n_results=top_k,
        where_filter=where_filter
    )
    return results
