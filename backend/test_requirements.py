import requests
import json

BASE = "http://localhost:8000/api"
results = []

def get_token(username):
    r = requests.post(f"{BASE}/auth/login", json={"username": username, "password": "password123"})
    return r.json()["access_token"]

# ======= 1. Test Authentication =======
print("=" * 60)
print("TEST 1: JWT Authentication")
print("=" * 60)

for user, role in [("admin","admin"), ("sarah.johnson","hr"), ("michael.chen","engineering"), ("emily.rodriguez","finance"), ("robert.garcia","compliance")]:
    r = requests.post(f"{BASE}/auth/login", json={"username": user, "password": "password123"})
    data = r.json()
    has_token = bool(data.get("access_token"))
    status = "PASS" if r.status_code == 200 and has_token else "FAIL"
    print(f"  {status}: Login {user} ({role}) - token: {has_token}")
    results.append((f"Auth-{role}", status))

r = requests.post(f"{BASE}/auth/login", json={"username": "hacker", "password": "wrong"})
status = "PASS" if r.status_code == 401 else "FAIL"
print(f"  {status}: Invalid login rejected (status {r.status_code})")
results.append(("Auth-invalid", status))

# ======= 2. Test RBAC Enforcement =======
print()
print("=" * 60)
print("TEST 2: RBAC Access Control")
print("=" * 60)

eng_token = get_token("michael.chen")
eng_headers = {"Authorization": f"Bearer {eng_token}"}

# Engineering -> HR salary (should be DENIED)
r = requests.post(f"{BASE}/chat/query", json={"query": "Show salary records for all employees"}, headers=eng_headers)
data = r.json()
denied = data.get("access_denied", False) or "Access Denied" in data.get("response", "")
status = "PASS" if denied else "FAIL"
print(f"  {status}: Engineering -> HR salary (DENIED expected): denied={denied}")
results.append(("RBAC-eng-hr-denied", status))

# Engineering -> Engineering data (should be ALLOWED)
r = requests.post(f"{BASE}/chat/query", json={"query": "What deployment failures occurred?"}, headers=eng_headers)
data = r.json()
has_data = len(data.get("sources", [])) > 0
status = "PASS" if has_data and not data.get("access_denied") else "FAIL"
print(f"  {status}: Engineering -> Engineering data (ALLOWED expected): sources={len(data.get('sources', []))}")
results.append(("RBAC-eng-eng-allowed", status))

# Finance -> Compliance (should be DENIED)
fin_token = get_token("emily.rodriguez")
fin_headers = {"Authorization": f"Bearer {fin_token}"}
r = requests.post(f"{BASE}/chat/query", json={"query": "Show compliance audit findings"}, headers=fin_headers)
data = r.json()
denied = data.get("access_denied", False) or "Access Denied" in data.get("response", "")
status = "PASS" if denied else "FAIL"
print(f"  {status}: Finance -> Compliance (DENIED expected): denied={denied}")
results.append(("RBAC-fin-comp-denied", status))

# HR -> Finance invoices (should be DENIED)
hr_token = get_token("sarah.johnson")
hr_headers = {"Authorization": f"Bearer {hr_token}"}
r = requests.post(f"{BASE}/chat/query", json={"query": "Show all vendor invoices"}, headers=hr_headers)
data = r.json()
denied = data.get("access_denied", False) or "Access Denied" in data.get("response", "")
status = "PASS" if denied else "FAIL"
print(f"  {status}: HR -> Finance invoices (DENIED expected): denied={denied}")
results.append(("RBAC-hr-fin-denied", status))

# Admin -> Everything (should be ALLOWED)
admin_token = get_token("admin")
admin_headers = {"Authorization": f"Bearer {admin_token}"}
r = requests.post(f"{BASE}/chat/query", json={"query": "Show salary records"}, headers=admin_headers)
data = r.json()
status = "PASS" if not data.get("access_denied") and len(data.get("sources", [])) > 0 else "FAIL"
print(f"  {status}: Admin -> HR salary (ALLOWED expected): sources={len(data.get('sources', []))}")
results.append(("RBAC-admin-all-access", status))

# No token -> Rejected
r = requests.post(f"{BASE}/chat/query", json={"query": "Show data"})
status = "PASS" if r.status_code in [401, 403, 422] else "FAIL"
print(f"  {status}: No auth token (REJECTED expected): status={r.status_code}")
results.append(("RBAC-no-token", status))

# ======= 3. Test Intelligent Retrieval =======
print()
print("=" * 60)
print("TEST 3: Intelligent Retrieval")
print("=" * 60)

# Semantic search
r = requests.post(f"{BASE}/chat/query", json={"query": "What are the deployment procedures?"}, headers=eng_headers)
data = r.json()
src_count = len(data.get("sources", []))
conf = data.get("confidence_score", 0)
status = "PASS" if src_count > 0 and conf > 0 else "FAIL"
print(f"  {status}: Semantic search: {src_count} sources, confidence={conf}")
results.append(("Retrieval-semantic", status))

# Cross-source retrieval (query touches multiple file types)
r = requests.post(f"{BASE}/chat/query", json={"query": "Show production alerts and deployment logs"}, headers=eng_headers)
data = r.json()
sources = data.get("sources", [])
source_files = set(s.get("source", "") for s in sources)
multi_source = len(source_files) > 1
status = "PASS" if multi_source else "FAIL"
print(f"  {status}: Cross-source retrieval: files={source_files}")
results.append(("Retrieval-cross-source", status))

# Query-aware routing
r = requests.post(f"{BASE}/chat/query", json={"query": "List production alerts with critical severity"}, headers=eng_headers)
data = r.json()
eng_sources = [s for s in data.get("sources", []) if s.get("department") == "Engineering"]
status = "PASS" if len(eng_sources) > 0 else "FAIL"
print(f"  {status}: Query routing to Engineering: {len(eng_sources)} eng sources")
results.append(("Retrieval-routing", status))

# ======= 4. Test Explainability =======
print()
print("=" * 60)
print("TEST 4: Explainability & Citations")
print("=" * 60)

r = requests.post(f"{BASE}/chat/query", json={"query": "What is the PTO policy?"}, headers=hr_headers)
data = r.json()
sources = data.get("sources", [])
first = sources[0] if sources else {}

checks = [
    ("Citation support", len(sources) > 0, f"{len(sources)} citations"),
    ("Confidence indicator", "confidence_score" in data, f"{data.get('confidence_score')}"),
    ("Retrieval traceability", "retrieval_time_ms" in data, f"{data.get('retrieval_time_ms')}ms"),
    ("Source snippets", bool(first.get("snippet")), f"has_snippet={bool(first.get('snippet'))}"),
    ("Relevance scores", bool(first.get("relevance_score")), f"score={first.get('relevance_score')}"),
    ("Source attribution", bool(first.get("source")), f"file={first.get('source')}"),
    ("Department tagging", bool(first.get("department")), f"dept={first.get('department')}"),
]
for name, passed, detail in checks:
    status = "PASS" if passed else "FAIL"
    print(f"  {status}: {name}: {detail}")
    results.append((f"Explain-{name.replace(' ','-')}", status))

# ======= 5. Test Audit Logging =======
print()
print("=" * 60)
print("TEST 5: Audit Logging")
print("=" * 60)

r = requests.get(f"{BASE}/admin/audit-logs", headers=admin_headers)
logs = r.json()
denied_logs = [l for l in logs if l.get("status") == "denied"]
print(f"  {'PASS' if len(logs) > 0 else 'FAIL'}: Audit logs recorded: {len(logs)} entries")
print(f"  {'PASS' if len(denied_logs) > 0 else 'FAIL'}: Denied actions logged: {len(denied_logs)} denied")
results.append(("Audit-recorded", "PASS" if len(logs) > 0 else "FAIL"))
results.append(("Audit-denials", "PASS" if len(denied_logs) > 0 else "FAIL"))

# ======= 6. Test Multi-format Data =======
print()
print("=" * 60)
print("TEST 6: Multi-format Data Handling")
print("=" * 60)

r = requests.get(f"{BASE}/admin/documents", headers=admin_headers)
docs = r.json()
pdf_docs = [d for d in docs if d["doc_type"] == "pdf"]
csv_docs = [d for d in docs if d["doc_type"] == "csv"]
json_docs = [d for d in docs if d["doc_type"] == "json"]
print(f"  {'PASS' if len(pdf_docs) > 0 else 'FAIL'}: PDF documents: {len(pdf_docs)}")
print(f"  {'PASS' if len(csv_docs) > 0 else 'FAIL'}: CSV datasets: {len(csv_docs)}")
print(f"  {'PASS' if len(json_docs) > 0 else 'FAIL'}: JSON logs: {len(json_docs)}")
results.append(("Data-pdf", "PASS" if len(pdf_docs) > 0 else "FAIL"))
results.append(("Data-csv", "PASS" if len(csv_docs) > 0 else "FAIL"))
results.append(("Data-json", "PASS" if len(json_docs) > 0 else "FAIL"))

# ======= 7. Test Grounded Response (No Hallucination) =======
print()
print("=" * 60)
print("TEST 7: Grounded Response (Anti-Hallucination)")
print("=" * 60)

r = requests.post(f"{BASE}/chat/query", json={"query": "What is the company stock price today?"}, headers=admin_headers)
data = r.json()
response_text = data.get("response", "")
# System should indicate it doesn't have this info or return low confidence
low_conf = data.get("confidence_score", 1.0) < 0.7
has_note = "Note" in response_text or "retrieval" in response_text.lower()
status = "PASS" if low_conf else "FAIL"
print(f"  {status}: Out-of-scope query: confidence={data.get('confidence_score')} (should be low)")
results.append(("Grounded-low-conf", status))

# ======= FINAL SUMMARY =======
print()
print("=" * 60)
print("FINAL RESULTS SUMMARY")
print("=" * 60)
passed_count = sum(1 for _, s in results if s == "PASS")
failed_count = sum(1 for _, s in results if s == "FAIL")
for name, status in results:
    emoji = "+" if status == "PASS" else "X"
    print(f"  [{emoji}] {name}: {status}")
print(f"\nTotal: {passed_count}/{passed_count + failed_count} PASSED ({failed_count} failed)")
