"""Pure retrieval helpers; no model downloads or API calls at import time."""
from pathlib import PurePosixPath
import re

REFUSAL = "I don't have enough information."


def source_name(value):
    return PurePosixPath(str(value).replace("\\", "/")).name or "unknown"


def build_evidence(results, threshold):
    """FAISS returns squared L2 distance: smaller is closer, not confidence."""
    evidence = []
    for document, distance in results:
        if distance > threshold:
            continue
        evidence.append({
            "id": len(evidence) + 1,
            "source": source_name(document.metadata.get("source", "unknown")),
            "excerpt": document.page_content,
            "distance": round(float(distance), 4),
        })
    return evidence


def finalize_answer(answer, evidence):
    if not isinstance(answer, str) or not answer.strip():
        raise ValueError("The model returned an empty response")
    if REFUSAL.lower().rstrip(".") in answer.lower():
        return {"answer": REFUSAL, "sources": [], "citations": [], "retrieved_context": evidence}
    identifiers = {int(value) for value in re.findall(r"\[(\d+)\]", answer)}
    citations = [item for item in evidence if item["id"] in identifiers]
    # Only passages explicitly referenced in the answer are labeled citations.
    return {
        "answer": answer.strip(),
        "sources": sorted({item["source"] for item in citations}),
        "citations": citations,
        "retrieved_context": evidence,
    }
