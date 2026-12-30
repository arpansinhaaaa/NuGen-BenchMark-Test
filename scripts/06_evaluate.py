#!/usr/bin/env python3
"""Job 6: compare the aligned model against its base model on the benchmark.

Usage:
    python3 scripts/06_evaluate.py
    python3 scripts/06_evaluate.py --compare
"""

from __future__ import annotations

import argparse
import json
import sys
import time

from _env import (
    ApiError,
    REPO_ROOT,
    append_build_log,
    api_request,
    get_env,
    print_next,
    require_api_key,
    set_env_value,
)

POLL_INTERVAL_SECONDS = 15
POLL_TIMEOUT_SECONDS = 30 * 60
RAW_RESULTS_FILE = REPO_ROOT / "eval" / "results-raw.json"
SIDE_BY_SIDE_FILE = REPO_ROOT / "eval" / "side-by-side.json"

COMPARE_QUESTIONS = [
    "How do I start a developer ambassador programme from zero?",
    "What metrics should a DevRel team track?",
    "How do I run a hackathon that developers actually finish?",
    "How do I benchmark LLM APIs fairly?",
    "How do I grow a student developer community from 0 to 1,000 members?",
]

SYSTEM_PROMPT = (
    "You are the DevRel Expert, a domain-aligned assistant trained on Arpan Sinha's "
    "developer relations and community writing. Answer questions about ambassador "
    "programmes, hackathons, community building, developer marketing, and benchmarking "
    "LLM APIs. Be concrete, use real numbers from the knowledge, and say when a question "
    "is outside your domain."
)


def run_comparison_evaluation() -> int:
    aligned_model_id = get_env("NUGEN_MODEL_ID")
    base_model_id = get_env("NUGEN_BASE_MODEL_ID")
    benchmark_id = get_env("NUGEN_BENCHMARK_ID")

    if not aligned_model_id:
        print("NUGEN_MODEL_ID is empty. Run scripts/04_align.py first.")
        return 1
    if not base_model_id:
        print("NUGEN_BASE_MODEL_ID is empty. Run scripts/01_check_key.py first.")
        return 1
    if not benchmark_id:
        print("NUGEN_BENCHMARK_ID is empty. Run scripts/03_create_benchmark.py first.")
        return 1

    payload = {
        "model_id": aligned_model_id,
        "baseline_model_id": base_model_id,
        "benchmark_id": benchmark_id,
        "evaluation_name": "DevRel Expert: aligned vs base",
    }
    print("Creating comparison evaluation:")
    print(f"  model_id (aligned): {aligned_model_id}")
    print(f"  baseline_model_id: {base_model_id}")
    print(f"  benchmark_id: {benchmark_id}")

    try:
        response = api_request("POST", "/api/v3/evaluations/create", json_body=payload)
    except ApiError:
        print("\nEvaluation creation failed. Fix the error above, then rerun this script.")
        return 1

    evaluation_id = response.get("evaluation_id") if isinstance(response, dict) else None
    if not evaluation_id:
        print("Unexpected evaluation create response:")
        print(json.dumps(response, indent=2)[:4000])
        return 1

    set_env_value("NUGEN_EVALUATION_ID", evaluation_id)
    print(f"evaluation_id: {evaluation_id}")
    print(f"initial status: {response.get('status')}")
    append_build_log(
        "Job 6",
        "POST /api/v3/evaluations/create (comparison mode)",
        f"evaluation_id={evaluation_id}",
        str(response.get("status", "PROCESSING")),
        "-",
        f"model_id={aligned_model_id}, baseline_model_id={base_model_id}, benchmark_id={benchmark_id}",
    )

    print(f"\nPolling evaluation status every {POLL_INTERVAL_SECONDS}s ...")
    started = time.time()
    last_status = None
    status = "PROCESSING"

    while status not in ("READY", "FAILED"):
        if time.time() - started > POLL_TIMEOUT_SECONDS:
            print(f"\nTimed out after {POLL_TIMEOUT_SECONDS}s waiting for evaluation {evaluation_id}.")
            return 1
        try:
            status_payload = api_request("GET", f"/api/v3/evaluations/{evaluation_id}/status")
        except ApiError:
            print("\nEvaluation status check failed. Fix the error above, then rerun.")
            return 1
        status = str(status_payload.get("status", "UNKNOWN"))
        if status != last_status:
            elapsed = time.time() - started
            print(f"  [{time.strftime('%H:%M:%S')}] status={status} (elapsed {elapsed:.0f}s)")
            append_build_log(
                "Job 6",
                f"Evaluation status poll ({evaluation_id})",
                f"evaluation_id={evaluation_id}",
                status,
                f"{elapsed:.0f}s",
                f"error={status_payload.get('error')}" if status_payload.get("error") else "status change",
            )
            last_status = status
        if status not in ("READY", "FAILED"):
            time.sleep(POLL_INTERVAL_SECONDS)

    if status == "FAILED":
        print(f"\nEvaluation {evaluation_id} FAILED.")
        return 1

    try:
        results = api_request("GET", f"/api/v3/evaluations/{evaluation_id}/results")
    except ApiError:
        print("\nFetching evaluation results failed. Fix the error above, then rerun.")
        return 1

    RAW_RESULTS_FILE.parent.mkdir(parents=True, exist_ok=True)
    RAW_RESULTS_FILE.write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"\nSaved raw results to {RAW_RESULTS_FILE.relative_to(REPO_ROOT)}")
    print(json.dumps(results, indent=2, ensure_ascii=False)[:6000])

    append_build_log(
        "Job 6",
        f"Evaluation finished ({evaluation_id})",
        f"evaluation_id={evaluation_id}",
        "READY",
        f"{time.time() - started:.0f}s",
        f"results saved to {RAW_RESULTS_FILE.relative_to(REPO_ROOT)}",
    )
    print_next("python3 scripts/06_evaluate.py --compare (optional side-by-side answers)")
    return 0


def chat_once(model_id: str, question: str) -> dict:
    payload = {
        "model": model_id,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": question},
        ],
        "max_tokens": 700,
        "temperature": 0.4,
        "stream": False,
    }
    try:
        response = api_request("POST", "/api/v3/inference/chat/completions", json_body=payload, timeout=180)
    except ApiError as exc:
        return {"error": f"HTTP {exc.status}: {exc.body}"}
    choices = response.get("choices") or []
    answer = choices[0].get("message", {}).get("content", "").strip() if choices else ""
    return {
        "answer": answer,
        "confidence_score": response.get("confidence_score"),
        "usage": response.get("usage"),
    }


def run_side_by_side() -> int:
    aligned_model_id = get_env("NUGEN_MODEL_ID")
    base_model_id = get_env("NUGEN_BASE_MODEL_ID")
    if not aligned_model_id or not base_model_id:
        print("NUGEN_MODEL_ID and NUGEN_BASE_MODEL_ID are required for --compare.")
        return 1

    rows = []
    for question in COMPARE_QUESTIONS:
        print(f"\nQ: {question}")
        aligned = chat_once(aligned_model_id, question)
        base = chat_once(base_model_id, question)
        rows.append({"question": question, "aligned": aligned, "base": base})
        print(f"  aligned: {'error' if 'error' in aligned else str(aligned.get('answer', ''))[:160]}")
        print(f"  base:    {'error' if 'error' in base else str(base.get('answer', ''))[:160]}")

    SIDE_BY_SIDE_FILE.parent.mkdir(parents=True, exist_ok=True)
    SIDE_BY_SIDE_FILE.write_text(json.dumps(rows, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"\nSaved side-by-side answers to {SIDE_BY_SIDE_FILE.relative_to(REPO_ROOT)}")
    append_build_log(
        "Job 6",
        "Side-by-side chat comparison",
        f"model_id={aligned_model_id}, base_model_id={base_model_id}",
        "done",
        "-",
        f"{len(rows)} questions saved to {SIDE_BY_SIDE_FILE.relative_to(REPO_ROOT)}",
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Evaluate aligned vs base model on the benchmark.")
    parser.add_argument(
        "--compare",
        action="store_true",
        help="Run 5 direct side-by-side chat prompts against aligned and base models.",
    )
    args = parser.parse_args()

    require_api_key()
    if args.compare:
        return run_side_by_side()
    return run_comparison_evaluation()


if __name__ == "__main__":
    sys.exit(main())
