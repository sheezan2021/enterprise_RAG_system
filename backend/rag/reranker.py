def rerank_results(results: list[dict], query: str) -> list[dict]:
    """Re-rank retrieved results based on relevance signals"""
    for result in results:
        score = result.get("relevance_score", 0)
        content = result.get("content", "").lower()
        query_terms = query.lower().split()
        # Boost score based on keyword overlap
        keyword_matches = sum(1 for term in query_terms if term in content and len(term) > 3)
        keyword_boost = min(keyword_matches * 0.05, 0.2)
        # Boost for exact phrase matches
        if query.lower() in content:
            keyword_boost += 0.15
        # Penalize very short chunks
        if len(content) < 50:
            keyword_boost -= 0.1
        result["relevance_score"] = min(round(score + keyword_boost, 4), 1.0)
    # Sort by adjusted score
    results.sort(key=lambda x: x["relevance_score"], reverse=True)
    return results


def calculate_confidence(results: list[dict]) -> float:
    """Calculate overall confidence score from retrieval results"""
    if not results:
        return 0.0
    scores = [r["relevance_score"] for r in results]
    top_score = scores[0] if scores else 0
    avg_score = sum(scores) / len(scores) if scores else 0
    # Weighted confidence: 60% top result, 40% average
    confidence = (top_score * 0.6) + (avg_score * 0.4)
    return round(min(confidence, 1.0), 2)
