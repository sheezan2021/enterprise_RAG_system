DEPARTMENT_KEYWORDS = {
    "HR": [
        "employee", "hire", "hiring", "recruiter", "recruiting", "onboarding",
        "handbook", "policy", "policies", "benefits", "leave", "pto", "vacation",
        "salary", "compensation", "bonus", "payroll", "hr", "human resources",
        "termination", "resignation", "performance review", "probation",
        "harassment", "conduct", "training", "headcount", "parental leave"
    ],
    "Finance": [
        "invoice", "billing", "payment", "revenue", "expense", "budget",
        "financial", "finance", "quarterly", "q1", "q2", "q3", "q4",
        "profit", "loss", "margin", "cash flow", "accounts", "payable",
        "receivable", "vendor", "cost", "tax", "audit", "fiscal",
        "opex", "capex", "roi", "arr", "mrr"
    ],
    "Engineering": [
        "deploy", "deployment", "kubernetes", "k8s", "docker", "ci/cd",
        "pipeline", "service", "microservice", "api", "gateway", "server",
        "database", "redis", "cache", "alert", "incident", "outage",
        "cpu", "memory", "latency", "uptime", "sre", "devops",
        "rollback", "pod", "container", "aws", "cloud", "infrastructure",
        "monitoring", "production", "staging", "engineering", "code"
    ],
    "Compliance": [
        "compliance", "audit", "regulation", "gdpr", "soc", "pci",
        "risk", "security", "access control", "violation", "finding",
        "remediation", "policy violation", "data protection", "encryption",
        "certificate", "vulnerability", "penetration test"
    ],
    "General": [
        "company", "acme", "memo", "announcement", "all hands",
        "office", "team", "strategic", "initiative", "culture"
    ]
}


def detect_query_departments(query: str) -> list[str]:
    """Detect which departments a query is targeting based on keywords"""
    query_lower = query.lower()
    scores = {}
    for dept, keywords in DEPARTMENT_KEYWORDS.items():
        score = sum(1 for kw in keywords if kw in query_lower)
        if score > 0:
            scores[dept] = score
    if not scores:
        return ["General"]
    # Sort by score descending and return top departments
    sorted_depts = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    # Return departments with scores above threshold
    max_score = sorted_depts[0][1]
    return [dept for dept, score in sorted_depts if score >= max_score * 0.5]


def route_query(query: str, user_role: str) -> dict:
    """Route a query to the appropriate data sources based on intent and role"""
    target_departments = detect_query_departments(query)
    return {
        "query": query,
        "target_departments": target_departments,
        "user_role": user_role,
        "primary_department": target_departments[0] if target_departments else "General"
    }
