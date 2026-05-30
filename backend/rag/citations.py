def extract_citations(results: list[dict]) -> list[dict]:
    """Extract source citations from retrieval results"""
    citations = []
    seen_sources = set()
    for i, result in enumerate(results):
        meta = result.get("metadata", {})
        source = meta.get("source", "Unknown")
        department = meta.get("department", "Unknown")
        page = meta.get("page", "N/A")
        score = result.get("relevance_score", 0)
        citation_key = f"{source}_p{page}"
        if citation_key not in seen_sources:
            seen_sources.add(citation_key)
            citations.append({
                "index": len(citations) + 1,
                "source": source,
                "department": department,
                "page": page,
                "relevance_score": score,
                "snippet": result.get("content", "")[:200] + "..."
            })
    return citations


def format_citations_for_prompt(citations: list[dict]) -> str:
    """Format citations as text for LLM prompt context"""
    if not citations:
        return "No relevant sources found."
    lines = []
    for c in citations:
        lines.append(f"[Source {c['index']}] {c['source']} (Dept: {c['department']}, Page: {c['page']}, Relevance: {c['relevance_score']})")
    return "\n".join(lines)
