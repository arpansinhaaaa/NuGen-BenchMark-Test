#!/usr/bin/env python3
"""Job 5: deploy the aligned model and wait until it is serving.

Usage:
    python3 scripts/05_deploy.py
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
)

POLL_INTERVAL_SECONDS = 15
POLL_TIMEOUT_SECONDS = 30 * 60


def main() -> int:
    require_api_key()

    model_id = get_env("NUGEN_MODEL_ID")
    if not model_id:
        print("NUGEN_MODEL_ID is empty. Run scripts/04_align.py first.")
        return 1

    print(f"Deploying model: {model_id}")
    try:
        response = api_request("POST", f"/api/v3/models/{model_id}/deployment")
    except ApiError:
        print("\nDeployment request failed. Fix the error above, then rerun this script.")
        return 1

    print(f"Deployment response: {json.dumps(response)}")
    append_build_log(
        "Job 5",
        f"POST /api/v3/models/{model_id}/deployment",
        f"model_id={model_id}",
        "REQUESTED",
        "-",
        "deployment queued",
    )

    print(f"\nPolling deployment status every {POLL_INTERVAL_SECONDS}s ...")
    started = time.time()
    last_status = None

    while True:
        if time.time() - started > POLL_TIMEOUT_SECONDS:
            print(f"\nTimed out after {POLL_TIMEOUT_SECONDS}s waiting for deployment.")
            return 1

        try:
            status_payload = api_request("GET", f"/api/v3/models/{model_id}/deployment/status")
        except ApiError:
            print("\nDeployment status check failed. Fix the error above, then rerun.")
            return 1

        status = str(status_payload.get("status", "UNKNOWN"))
        error = status_payload.get("error")
        if status != last_status:
            elapsed = time.time() - started
            print(f"  [{time.strftime('%H:%M:%S')}] status={status} (elapsed {elapsed:.0f}s)")
            append_build_log(
                "Job 5",
                f"Deployment status poll ({model_id})",
                f"model_id={model_id}",
                status,
                f"{elapsed:.0f}s",
                f"error={error}" if error else "status change",
            )
            last_status = status

        if status == "DEPLOYED":
            duration = time.time() - started
            print(f"\nModel {model_id} is DEPLOYED in {duration:.0f}s.")
            append_build_log(
                "Job 5",
                f"Deployment finished ({model_id})",
                f"model_id={model_id}",
                "DEPLOYED",
                f"{duration:.0f}s",
                "model is serving inference",
            )
            print_next("python3 scripts/07_chat_cli.py")
            return 0

        if status == "UNDEPLOYED" and error:
            print(f"\nDeployment failed: {error}")
            append_build_log(
                "Job 5",
                f"Deployment failed ({model_id})",
                f"model_id={model_id}",
                "FAILED",
                f"{time.time() - started:.0f}s",
                f"error={error}",
            )
            return 1

        time.sleep(POLL_INTERVAL_SECONDS)


if __name__ == "__main__":
    sys.exit(main())
