import json
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy import event
from passlib.context import CryptContext
from db.models import Base, User, Role, Document, DocumentAccess
import os

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./enterprise_rag.db")

engine = create_async_engine(DATABASE_URL, echo=False)
async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


async def get_db():
    async with async_session() as session:
        try:
            yield session
        finally:
            await session.close()


async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    async with async_session() as session:
        from sqlalchemy import select
        result = await session.execute(select(Role))
        if not result.scalars().first():
            await seed_data(session)


async def seed_data(session: AsyncSession):
    roles = [
        Role(name="admin", description="Full system access", permissions=json.dumps(["read","write","delete","manage_users","manage_roles","view_audit","manage_documents"])),
        Role(name="hr", description="Human Resources department", permissions=json.dumps(["read","write","view_hr_docs","view_employee_data"])),
        Role(name="finance", description="Finance department", permissions=json.dumps(["read","write","view_finance_docs","view_invoices","view_reports"])),
        Role(name="engineering", description="Engineering department", permissions=json.dumps(["read","write","view_engineering_docs","view_alerts","view_deployments"])),
        Role(name="compliance", description="Compliance department", permissions=json.dumps(["read","write","view_compliance_docs","view_audit","view_reports"])),
    ]
    session.add_all(roles)
    hashed = pwd_context.hash("password123")
    users = [
        User(username="admin", email="admin@acmecorp.com", hashed_password=hashed, full_name="System Admin", department="Admin", role="admin"),
        User(username="sarah.johnson", email="sarah.johnson@acmecorp.com", hashed_password=hashed, full_name="Sarah Johnson", department="HR", role="hr"),
        User(username="michael.chen", email="michael.chen@acmecorp.com", hashed_password=hashed, full_name="Michael Chen", department="Engineering", role="engineering"),
        User(username="emily.rodriguez", email="emily.rodriguez@acmecorp.com", hashed_password=hashed, full_name="Emily Rodriguez", department="Finance", role="finance"),
        User(username="robert.garcia", email="robert.garcia@acmecorp.com", hashed_password=hashed, full_name="Robert Garcia", department="Compliance", role="compliance"),
        User(username="james.wilson", email="james.wilson@acmecorp.com", hashed_password=hashed, full_name="James Wilson", department="Engineering", role="engineering"),
    ]
    session.add_all(users)
    await session.commit()
    # Seed documents and access rules
    docs = [
        {"filename": "employee_handbook_2024.txt", "original_filename": "employee_handbook_2024.pdf", "doc_type": "pdf", "department": "HR", "access_level": "department", "description": "Employee handbook with HR policies", "roles": ["hr", "admin"]},
        {"filename": "engineering_deployment_guide.txt", "original_filename": "engineering_deployment_guide.pdf", "doc_type": "pdf", "department": "Engineering", "access_level": "department", "description": "Engineering deployment procedures", "roles": ["engineering", "admin"]},
        {"filename": "q2_finance_report.txt", "original_filename": "q2_finance_report.pdf", "doc_type": "pdf", "department": "Finance", "access_level": "department", "description": "Q2 2024 quarterly finance report", "roles": ["finance", "admin"]},
        {"filename": "compliance_audit_2024.txt", "original_filename": "compliance_audit_2024.pdf", "doc_type": "pdf", "department": "Compliance", "access_level": "restricted", "description": "Compliance audit findings 2024", "roles": ["compliance", "admin"]},
        {"filename": "company_wide_memo.txt", "original_filename": "company_wide_memo.pdf", "doc_type": "pdf", "department": "General", "access_level": "public", "description": "Company-wide strategic memo", "roles": ["admin", "hr", "finance", "engineering", "compliance"]},
        {"filename": "employees.csv", "original_filename": "employees.csv", "doc_type": "csv", "department": "HR", "access_level": "department", "description": "Employee records", "roles": ["hr", "admin"]},
        {"filename": "salary_records.csv", "original_filename": "salary_records.csv", "doc_type": "csv", "department": "HR", "access_level": "restricted", "description": "Salary and compensation data", "roles": ["hr", "finance", "admin"]},
        {"filename": "invoices.csv", "original_filename": "invoices.csv", "doc_type": "csv", "department": "Finance", "access_level": "department", "description": "Vendor invoices", "roles": ["finance", "admin"]},
        {"filename": "deployment_metrics.csv", "original_filename": "deployment_metrics.csv", "doc_type": "csv", "department": "Engineering", "access_level": "department", "description": "System deployment metrics", "roles": ["engineering", "admin"]},
        {"filename": "system_alerts.json", "original_filename": "system_alerts.json", "doc_type": "json", "department": "Engineering", "access_level": "department", "description": "Production system alerts", "roles": ["engineering", "admin"]},
        {"filename": "audit_trail.json", "original_filename": "audit_trail.json", "doc_type": "json", "department": "Compliance", "access_level": "restricted", "description": "Access audit trail logs", "roles": ["compliance", "admin"]},
        {"filename": "deployment_logs.json", "original_filename": "deployment_logs.json", "doc_type": "json", "department": "Engineering", "access_level": "department", "description": "CI/CD deployment logs", "roles": ["engineering", "admin"]},
    ]
    for doc_data in docs:
        roles_list = doc_data.pop("roles")
        doc = Document(**doc_data, status="indexed")
        session.add(doc)
        await session.flush()
        for role_name in roles_list:
            access = DocumentAccess(document_id=doc.id, role_name=role_name, permission_level="read")
            session.add(access)
    await session.commit()
