"""Transparent smoke evaluation, not a claim of factual accuracy.

Calls the real API and can incur model-provider charges. Default spacing respects
the default 10 requests/minute limit. Citation presence is not citation correctness.
"""
import argparse
import hashlib
from config import settings
from datetime import datetime, timezone
import json
from pathlib import Path
from time import perf_counter, sleep
import urllib.request
import urllib.error

BASE_DIR = Path(__file__).resolve().parent
REFUSAL = "i don't have enough information"


def score_response(response, case):
    if "error" in response:
        return {"passed": False, "reason": "API error", "has_citation": False}
    answer = response.get("answer", "").lower()
    refused = REFUSAL in answer
    missing = [word for word in case["expected_keywords"] if word.lower() not in answer]
    passed = (not refused and not missing) if case["should_answer"] else refused
    return {
        "passed": passed,
        "reason": "Keyword/refusal expectation met" if passed else "Keyword/refusal expectation not met",
        "missing_keywords": missing,
        "has_citation": bool(response.get("citations")),
    }


def ask(url, question):
    request = urllib.request.Request(
        url, data=json.dumps({"question": question}).encode(),
        headers={"Content-Type": "application/json"}, method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=65) as response:
            return json.load(response)
    except (urllib.error.URLError, TimeoutError) as error:
        return {"error": str(error)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://127.0.0.1:8000/ask")
    parser.add_argument("--interval", type=float, default=6.2)
    parser.add_argument("--output", type=Path, default=BASE_DIR / "eval_results.json")
    args = parser.parse_args()
    if args.interval < 0:
        parser.error("--interval must be nonnegative")
    cases = json.loads((BASE_DIR / "eval_cases.json").read_text())
    results = []
    for index, case in enumerate(cases):
        if index:
            sleep(args.interval)
        start = perf_counter()
        response = ask(args.url, case["question"])
        result = {**case, **score_response(response, case), "response": response,
                  "elapsed_ms": round((perf_counter() - start) * 1000)}
        results.append(result)
        print(f"{index + 1}/{len(cases)} {'PASS' if result['passed'] else 'FAIL'} {case['question']}", flush=True)
    answered = [result for result in results if result["should_answer"] and not result["response"].get("error") and REFUSAL not in result["response"].get("answer", "").lower()]
    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "metric": "keyword_and_refusal_pass_rate",
        "configuration": {
            "model": settings.llm_model,
            "embedding_model": settings.embedding_model,
            "retrieval_k": settings.retrieval_k,
            "similarity_threshold": settings.similarity_threshold,
            "configuration_source": "Local settings; verify these match the API deployment being evaluated.",
        },
        "dataset_sha256": hashlib.sha256((BASE_DIR / "eval_cases.json").read_bytes()).hexdigest(),
        "limitations": "15 hand-written cases; keyword matching is not factual correctness. Citation presence does not establish support. Review excerpts manually.",
        "total": len(results), "passed": sum(item["passed"] for item in results),
        "api_errors": sum("error" in item["response"] for item in results),
        "citation_presence_rate_for_answered_in_domain": (sum(item["has_citation"] for item in answered) / len(answered)) if answered else None,
        "results": results,
    }
    report["pass_rate"] = report["passed"] / report["total"]
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Keyword/refusal pass rate: {report['pass_rate']:.1%}. Report: {args.output}")


if __name__ == "__main__":
    main()
