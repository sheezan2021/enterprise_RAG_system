import os
import time
import json
from rag.query_router import route_query
from rag.retriever import hybrid_retrieve
from rag.reranker import rerank_results, calculate_confidence
from rag.citations import extract_citations, format_citations_for_prompt
from auth.rbac import get_allowed_departments

# Try to use Gemini, fall back to a simple template-based response
LLM_AVAILABLE = False
llm = None

try:
    api_key = os.getenv("GEMINI_API_KEY", "")
    if api_key and api_key != "your-gemini-api-key-here":
        from langchain_google_genai import ChatGoogleGenerativeAI
        llm = ChatGoogleGenerativeAI(
            model="gemini-1.5-flash",
            google_api_key=api_key,
            temperature=0.3,
            max_output_tokens=1024
        )
        LLM_AVAILABLE = True
except Exception as e:
    print(f"LLM initialization failed: {e}. Using template-based responses.")


SYSTEM_PROMPT = """You are an enterprise AI assistant for ACME Corporation. You help employees find information from company documents, databases, and logs.

RULES:
1. Only answer based on the provided context. Do not make up information.
2. Always cite your sources using [Source N] format.
3. If the context doesn't contain enough information, say so clearly.
4. Be concise but thorough.
5. Never reveal information from departments the user doesn't have access to.
6. Format your response in a professional, clear manner.

USER ROLE: {user_role}
USER DEPARTMENT: {user_department}
ALLOWED DEPARTMENTS: {allowed_departments}

RETRIEVED CONTEXT:
{context}

SOURCE REFERENCES:
{citations}

USER QUERY: {query}

Provide a grounded, cited response:"""


def generate_response_template(query: str, context: str, citations_text: str) -> str:
    """Fallback template-based response when no LLM is available"""
    response = f"Based on the retrieved enterprise documents, here is the relevant information:\n\n"
    response += f"**Query:** {query}\n\n"
    response += f"**Relevant Information:**\n{context[:1500]}\n\n"
    response += f"**Sources:**\n{citations_text}\n\n"
    response += "*Note: This response is generated from document retrieval. Configure a Gemini API key for AI-powered responses.*"
    return response


async def process_query(
    query: str,
    user_role: str,
    user_department: str,
    top_k: int = 5
) -> dict:
    """Main RAG orchestration pipeline"""
    start_time = time.time()
    # Step 1: Route query to target departments
    routing = route_query(query, user_role)
    target_departments = routing["target_departments"]
    # Step 2: Check access - determine which target departments user can access
    allowed = get_allowed_departments(user_role)
    accessible_depts = [d for d in target_departments if d in allowed]
    denied_depts = [d for d in target_departments if d not in allowed]
    # If user is trying to access departments they can't
    if denied_depts and not accessible_depts:
        return {
            "response": f"⛔ Access Denied. Your role '{user_role}' does not have permission to access {', '.join(denied_depts)} department documents. Please contact your administrator for access.",
            "sources": [],
            "confidence_score": 0.0,
            "retrieval_time_ms": 0,
            "generation_time_ms": 0,
            "total_chunks": 0,
            "access_denied": True,
            "denied_departments": denied_depts
        }
    # Step 3: Retrieve relevant chunks
    retrieval_start = time.time()
    results = hybrid_retrieve(
        query=query,
        user_role=user_role,
        target_departments=accessible_depts if accessible_depts else None,
        top_k=top_k
    )
    retrieval_time = int((time.time() - retrieval_start) * 1000)
    # Step 4: Re-rank results
    results = rerank_results(results, query)
    # Step 5: Calculate confidence
    confidence = calculate_confidence(results)
    # Step 6: Extract citations
    citations = extract_citations(results)
    citations_text = format_citations_for_prompt(citations)
    # Step 7: Build context from top results
    context_parts = []
    for r in results[:top_k]:
        context_parts.append(r["content"])
    context = "\n\n---\n\n".join(context_parts)
    # Step 8: Generate response
    gen_start = time.time()
    if LLM_AVAILABLE and llm:
        try:
            prompt = SYSTEM_PROMPT.format(
                user_role=user_role,
                user_department=user_department,
                allowed_departments=", ".join(allowed),
                context=context,
                citations=citations_text,
                query=query
            )
            response = llm.invoke(prompt)
            answer = response.content
        except Exception as e:
            answer = generate_response_template(query, context, citations_text)
    else:
        answer = generate_response_template(query, context, citations_text)
    generation_time = int((time.time() - gen_start) * 1000)
    # Add access denial warning if some departments were restricted
    if denied_depts:
        answer += f"\n\n⚠️ *Note: Some results from {', '.join(denied_depts)} department(s) were excluded due to access restrictions.*"
    total_time = int((time.time() - start_time) * 1000)
    return {
        "response": answer,
        "sources": citations,
        "confidence_score": confidence,
        "retrieval_time_ms": retrieval_time,
        "generation_time_ms": generation_time,
        "total_time_ms": total_time,
        "total_chunks": len(results),
        "target_departments": target_departments,
        "accessible_departments": accessible_depts,
        "denied_departments": denied_depts,
        "access_denied": False
    }
