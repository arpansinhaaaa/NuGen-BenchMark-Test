#!/usr/bin/env python3
"""Job 3: upload the curated 50-question benchmark to Nugen.

Usage:
    python3 scripts/03_create_benchmark.py
"""

from __future__ import annotations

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

BENCHMARK_FILE = REPO_ROOT / "eval" / "benchmark-questions.json"
BENCHMARK_NAME = "DevRel Expert Benchmark"
BENCHMARK_DESCRIPTION = (
    "50 prompts on DevRel, ambassador programmes, hackathons, community building, "
    "and LLM API benchmarking, grounded in Arpan Sinha's public writing."
)
EXPECTED_SAMPLES = 50
POLL_INTERVAL_SECONDS = 5
POLL_TIMEOUT_SECONDS = 10 * 60


def load_samples() -> list[dict]:
    if not BENCHMARK_FILE.exists():
        print(f"Benchmark file not found: {BENCHMARK_FILE}")
        sys.exit(1)
    samples = json.loads(BENCHMARK_FILE.read_text(encoding="utf-8"))
    if not isinstance(samples, list):
        print("Benchmark file must contain a JSON array.")
        sys.exit(1)
    for index, sample in enumerate(samples, start=1):
        if not isinstance(sample, dict):
            print(f"Sample {index} is not an object.")
            sys.exit(1)
        for field in ("sample_num", "instruction", "response"):
            if not sample.get(field):
                print(f"Sample {index} is missing required field: {field}")
                sys.exit(1)
    if len(samples) != EXPECTED_SAMPLES:
        print(f"Expected {EXPECTED_SAMPLES} samples, found {len(samples)}.")
        sys.exit(1)
    return samples


def upload_benchmark(document_id: str, content: bytes):
    """Upload with benchmark_name first; fall back to name if the API rejects it."""
    base_fields = [
        ("document_id", document_id),
        ("description", BENCHMARK_DESCRIPTION),
    ]
    files = [("file", BENCHMARK_FILE.name, content, "application/json")]

    for field_name in ("benchmark_name", "name"):
        fields = base_fields + [(field_name, BENCHMARK_NAME)]
        try:
            response = api_request(
                "POST",
                "/api/v3/benchmarks/upload",
                fields=fields,
                files=files,
                timeout=300,
            )
            print(f"Benchmark upload accepted using form field: {field_name}")
            return response, field_name
        except ApiError as exc:
            if field_name == "benchmark_name" and exc.status in (400, 422):
                print("Retrying benchmark upload with form field 'name' ...")
                continue
            raise
    raise RuntimeError("Benchmark upload failed with both field names.")


def main() -> int:
    require_api_key()

    samples = load_samples()
    print(f"Loaded {len(samples)} benchmark samples from {BENCHMARK_FILE.name}.")

    knowledge_ids = [item.strip() for item in get_env("NUGEN_KNOWLEDGE_IDS").split(",") if item.strip()]
    if not knowledge_ids:
        print("NUGEN_KNOWLEDGE_IDS is empty. Run scripts/02_upload_knowledge.py first.")
        return 1
    document_id = knowledge_ids[0]
    print(f"Associating benchmark with document_id: {document_id}")

    content = BENCHMARK_FILE.read_bytes()
    try:
        response, field_name = upload_benchmark(document_id, content)
    except ApiError:
        print("\nBenchmark upload failed. Fix the error above, then rerun this script.")
        return 1

    benchmark_id = response.get("benchmark_id") if isinstance(response, dict) else None
    if not benchmark_id:
        print("Unexpected benchmark upload response:")
        print(json.dumps(response, indent=2)[:4000])
        return 1

    n_samples = response.get("n_samples")
    status = str(response.get("status", "UNKNOWN"))
    print(f"benchmark_id: {benchmark_id}")
    print(f"n_samples: {n_samples}")
    print(f"status: {status}")

    if n_samples != EXPECTED_SAMPLES:
        print(f"Warning: expected {EXPECTED_SAMPLES} samples, API returned {n_samples}.")

    started = time.time()
    while status not in ("READY", "FAILED"):
        if time.time() - started > POLL_TIMEOUT_SECONDS:
            print(f"\nTimed out waiting for benchmark {benchmark_id} to reach READY.")
            return 1
        time.sleep(POLL_INTERVAL_SECONDS)
        try:
            status_payload = api_request("GET", f"/api/v3/benchmarks/{benchmark_id}/status")
        except ApiError:
            print("\nBenchmark status check failed. Fix the error above, then rerun.")
            return 1
        new_status = str(status_payload.get("status", "UNKNOWN"))
        if new_status != status:
            print(f"  [{time.strftime('%H:%M:%S')}] {benchmark_id}: {new_status}")
        status = new_status

    if status == "FAILED":
        print(f"\nBenchmark {benchmark_id} FAILED.")
        append_build_log(
            "Job 3",
            "POST /api/v3/benchmarks/upload",
            f"benchmark_id={benchmark_id}",
            "FAILED",
            f"{time.time() - started:.1f}s",
            f"field={field_name}, n_samples={n_samples}",
        )
        return 1

    set_env_value("NUGEN_BENCHMARK_ID", benchmark_id)
    print(f"\nBenchmark READY. Saved NUGEN_BENCHMARK_ID={benchmark_id} to .env.local.")

    append_build_log(
        "Job 3",
        "POST /api/v3/benchmarks/upload",
        f"benchmark_id={benchmark_id}",
        "READY",
        f"{time.time() - started:.1f}s",
        f"field={field_name}, n_samples={n_samples}, document_id={document_id}",
    )
    print_next("python3 scripts/04_align.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
