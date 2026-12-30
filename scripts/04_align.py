#!/usr/bin/env python3
"""Job 4: create an alignment project and poll until it finishes.

Usage:
    python3 scripts/04_align.py
"""

from __future__ import annotations

import json
import sys
import time

from _env import (
    ApiError,
    append_build_log,
    api_request,
    get_env,
    print_next,
    require_api_key,
    set_env_value,
)

ALIGNMENT_NAME = "DevRel Expert Alignment"
ALIGNMENT_DESCRIPTION = (
    "Domain alignment of the DevRel Expert model on Arpan Sinha's public writing: "
    "ambassador programmes, hackathons, community building, and LLM API benchmarking."
)
POLL_INTERVAL_SECONDS = 30
POLL_TIMEOUT_SECONDS = 2 * 60 * 60
DONE_STATUSES = {"READY", "COMPLETED"}
FAILED_STATUSES = {"FAILED", "ERROR", "STOPPED"}


def fetch_detail(alignment_id: str) -> dict:
    try:
        detail = api_request("GET", f"/api/v3/alignment-projects/{alignment_id}")
        return detail if isinstance(detail, dict) else {}
    except ApiError:
        return {}


def main() -> int:
    require_api_key()

    base_model_id = get_env("NUGEN_BASE_MODEL_ID")
    benchmark_id = get_env("NUGEN_BENCHMARK_ID")
    knowledge_ids = [item.strip() for item in get_env("NUGEN_KNOWLEDGE_IDS").split(",") if item.strip()]
    alignment_id = get_env("NUGEN_ALIGNMENT_ID")

    if not base_model_id:
        print("NUGEN_BASE_MODEL_ID is empty. Run scripts/01_check_key.py first.")
        return 1
    if not benchmark_id:
        print("NUGEN_BENCHMARK_ID is empty. Run scripts/03_create_benchmark.py first.")
        return 1
    if not knowledge_ids:
        print("NUGEN_KNOWLEDGE_IDS is empty. Run scripts/02_upload_knowledge.py first.")
        return 1

    if alignment_id:
        print(f"Resuming existing alignment project: {alignment_id}")
    else:
        payload = {
            "alignment_name": ALIGNMENT_NAME,
            "base_model_id": base_model_id,
            "document_ids": knowledge_ids,
            "benchmark_id": benchmark_id,
            "description": ALIGNMENT_DESCRIPTION,
        }
        print("Creating alignment project:")
        print(f"  base_model_id: {base_model_id}")
        print(f"  document_ids: {len(knowledge_ids)} knowledge item(s)")
        print(f"  benchmark_id: {benchmark_id}")
        try:
            response = api_request("POST", "/api/v3/alignment-projects/create", json_body=payload)
        except ApiError:
            print("\nAlignment creation failed. Fix the error above, then rerun this script.")
            return 1

        alignment_id = response.get("alignment_id") if isinstance(response, dict) else None
        if not alignment_id:
            print("Unexpected alignment create response:")
            print(json.dumps(response, indent=2)[:4000])
            return 1

        set_env_value("NUGEN_ALIGNMENT_ID", alignment_id)
        print(f"alignment_id: {alignment_id}")
        print(f"initial status: {response.get('status')}")
        append_build_log(
            "Job 4",
            "POST /api/v3/alignment-projects/create",
            f"alignment_id={alignment_id}",
            str(response.get("status", "QUEUED")),
            "-",
            f"base_model={base_model_id}, benchmark_id={benchmark_id}, documents={len(knowledge_ids)}",
        )

    print(f"\nPolling alignment status every {POLL_INTERVAL_SECONDS}s ...")
    started = time.time()
    last_status = None
    model_id = None

    while True:
        if time.time() - started > POLL_TIMEOUT_SECONDS:
            print(f"\nTimed out after {POLL_TIMEOUT_SECONDS}s waiting for alignment {alignment_id}.")
            return 1

        try:
            status_payload = api_request("GET", f"/api/v3/alignment-projects/{alignment_id}/status")
        except ApiError:
            print("\nAlignment status check failed. Fix the error above, then rerun this script.")
            return 1

        status = str(status_payload.get("status", "UNKNOWN"))
        if status != last_status:
            elapsed = time.time() - started
            print(f"  [{time.strftime('%H:%M:%S')}] status={status} (elapsed {elapsed:.0f}s)")
            append_build_log(
                "Job 4",
                f"Alignment status poll ({alignment_id})",
                f"alignment_id={alignment_id}",
                status,
                f"{elapsed:.0f}s",
                "status change",
            )
            last_status = status

        if status in DONE_STATUSES:
            detail = fetch_detail(alignment_id)
            model_id = (
                status_payload.get("model_id")
                or detail.get("model_id")
                or detail.get("aligned_model_id")
            )
            if not model_id:
                print("Alignment finished but no model_id was returned. Status payload:")
                print(json.dumps(status_payload, indent=2)[:4000])
                print("Detail payload:")
                print(json.dumps(detail, indent=2)[:4000])
                return 1
            break

        if status in FAILED_STATUSES:
            detail = fetch_detail(alignment_id)
            print(f"\nAlignment {alignment_id} ended with status {status}.")
            print("Status payload:")
            print(json.dumps(status_payload, indent=2)[:4000])
            print("Detail payload:")
            print(json.dumps(detail, indent=2)[:4000])
            append_build_log(
                "Job 4",
                f"Alignment failed ({alignment_id})",
                f"alignment_id={alignment_id}",
                status,
                f"{time.time() - started:.0f}s",
                f"error={detail.get('error') or status_payload.get('error')}",
            )
            return 1

        time.sleep(POLL_INTERVAL_SECONDS)

    duration = time.time() - started
    set_env_value("NUGEN_MODEL_ID", model_id)
    print(f"\nAlignment finished in {duration:.0f}s.")
    print(f"model_id: {model_id}")
    print("Saved NUGEN_MODEL_ID to .env.local.")

    append_build_log(
        "Job 4",
        f"Alignment finished ({alignment_id})",
        f"alignment_id={alignment_id}, model_id={model_id}",
        last_status or "READY",
        f"{duration:.0f}s",
        f"base_model={base_model_id}, benchmark_id={benchmark_id}",
    )
    print_next("python3 scripts/05_deploy.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
