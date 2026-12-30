#!/usr/bin/env python3
"""Job 1: verify the Nugen API key and list base models.

Usage:
    python3 scripts/01_check_key.py
    python3 scripts/01_check_key.py --set-base Qwen/Qwen2.5-0.5B-Instruct
"""

from __future__ import annotations

import argparse
import json
import sys

from _env import (
    ApiError,
    append_build_log,
    api_request,
    get_env,
    print_next,
    require_api_key,
    set_env_value,
)


def parse_params(value: str) -> float:
    """Turn '0.49B', '7B', or '350M' into a float number of billions."""
    text = str(value or "").strip().upper()
    if not text:
        return float("inf")
    multiplier = 1.0
    if text.endswith("B"):
        text = text[:-1]
    elif text.endswith("M"):
        text = text[:-1]
        multiplier = 0.001
    try:
        return float(text) * multiplier
    except ValueError:
        return float("inf")


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify the Nugen API key and list base models.")
    parser.add_argument(
        "--set-base",
        metavar="MODEL_ID",
        help="Set NUGEN_BASE_MODEL_ID to this model id and exit.",
    )
    args = parser.parse_args()

    require_api_key()

    if args.set_base:
        set_env_value("NUGEN_BASE_MODEL_ID", args.set_base)
        print(f"Saved NUGEN_BASE_MODEL_ID={args.set_base} to .env.local")
        return 0

    try:
        payload = api_request("GET", "/api/v3/models/base", params={"limit": 100})
    except ApiError:
        print("\nKey check failed. Fix the error above, then rerun this script.")
        return 1

    models = payload.get("models") if isinstance(payload, dict) else None
    if not isinstance(models, list):
        print("Unexpected response shape from GET /api/v3/models/base:")
        print(json.dumps(payload, indent=2)[:4000])
        return 1

    print(f"API key works. {len(models)} base model(s) returned.\n")
    header = f"{'model_id':<48} {'type':<20} {'params':<8} {'align':<6} {'infer':<6}"
    print(header)
    print("-" * len(header))
    for model in models:
        print(
            f"{str(model.get('model_id', '')):<48} "
            f"{str(model.get('type', '')):<20} "
            f"{str(model.get('parameters', '')):<8} "
            f"{str(model.get('alignment_ready', '')):<6} "
            f"{str(model.get('inference_ready', '')):<6}"
        )

    candidates = [
        model
        for model in models
        if model.get("alignment_ready") and model.get("type") == "text-generation"
    ]
    candidates.sort(key=lambda model: parse_params(model.get("parameters")))

    if not candidates:
        print("\nNo alignment-ready text-generation base models found.")
        print("Check the table above and pass one explicitly with --set-base <model_id>.")
        return 1

    print("\nAlignment-ready text-generation models (smallest first):")
    for model in candidates[:10]:
        print(f"  - {model.get('model_id')} ({model.get('parameters', '?')} params)")

    current = get_env("NUGEN_BASE_MODEL_ID")
    chosen = current or candidates[0]["model_id"]
    if not current:
        set_env_value("NUGEN_BASE_MODEL_ID", chosen)
        print(f"\nSelected smallest alignment-ready text model: {chosen}")
        print("Saved NUGEN_BASE_MODEL_ID to .env.local. Override with --set-base <model_id> if you prefer another.")
    else:
        print(f"\nNUGEN_BASE_MODEL_ID is already set to: {current}")

    append_build_log(
        "Job 1",
        "GET /api/v3/models/base",
        f"base_model={chosen}",
        "ok",
        "-",
        f"{len(models)} base models listed; {len(candidates)} alignment-ready text models",
    )
    print_next("python3 scripts/02_upload_knowledge.py (after knowledge/ files are ready)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
