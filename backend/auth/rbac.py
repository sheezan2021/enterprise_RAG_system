from fastapi import HTTPException, status
from db.models import User

# Role-to-department access mapping
ROLE_ACCESS_MAP = {
    "admin": ["HR", "Finance", "Engineering", "Compliance", "General", "Admin"],
    "hr": ["HR", "General"],
    "finance": ["Finance", "General", "HR"],  # Finance can see some HR data (salary)
    "engineering": ["Engineering", "General"],
    "compliance": ["Compliance", "General"],
}

# Restricted documents that need explicit access
RESTRICTED_DEPARTMENTS = {
    "salary_records.csv": ["hr", "finance", "admin"],
    "compliance_audit_2024.txt": ["compliance", "admin"],
    "audit_trail.json": ["compliance", "admin"],
}


def get_allowed_departments(user_role: str) -> list:
    return ROLE_ACCESS_MAP.get(user_role, ["General"])


def check_document_access(user: User, doc_department: str, doc_filename: str = None) -> bool:
    if user.role == "admin":
        return True
    # Check restricted documents first
    if doc_filename and doc_filename in RESTRICTED_DEPARTMENTS:
        return user.role in RESTRICTED_DEPARTMENTS[doc_filename]
    allowed = get_allowed_departments(user.role)
    return doc_department in allowed


def enforce_access(user: User, doc_department: str, doc_filename: str = None):
    if not check_document_access(user, doc_department, doc_filename):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Access denied. Your role '{user.role}' does not have permission to access {doc_department} documents."
        )


def get_rbac_filter(user_role: str) -> dict:
    """Returns ChromaDB where filter for RBAC-based retrieval"""
    if user_role == "admin":
        return {}
    allowed = get_allowed_departments(user_role)
    return {"department": {"$in": allowed}}


def require_role(*roles):
    """Dependency factory to require specific roles"""
    def role_checker(user: User):
        if user.role not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"This action requires one of these roles: {', '.join(roles)}"
            )
        return user
    return role_checker
