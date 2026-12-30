#!/usr/bin/env python3
"""Job 2: upload knowledge/ files to Nugen, wait until READY, save IDs.

Usage:
    python3 scripts/02_upload_knowledge.py
"""

from __future__ import annotations

import sys
import time
from pathlib import Path

from _env import (
    ApiError,
    REPO_ROOT,
    append_build_log,
    api_request,
    print_next,
    require_api_key,
    set_env_value,
)

KNOWLEDGE_DIR = REPO_ROOT / "knowledge"
MIN_WORDS = 500
POLL_INTERVAL_SECONDS = 5
POLL_TIMEOUT_SECONDS = 15 * 60
CATEGORY = "devrel"


def knowledge_files() -> list[Path]:
    if not KNOWLEDGE_DIR.exists():
        return []
    files = sorted(
        path
        for path in KNOWLEDGE_DIR.iterdir()
        if path.is_file() and path.suffix.lower() in {".md", ".txt"}
    )
    return files


def main() -> int:
    require_api_key()

    files = knowledge_files()
    if not files:
        print(f"No .md or .txt files found in {KNOWLEDGE_DIR}")
        return 1

    print(f"Found {len(files)} knowledge file(s):")
    short = []
    for path in files:
        words = len(path.read_text(encoding="utf-8").split())
        print(f"  - {path.name}: {words} words")
        if words < MIN_WORDS:
            short.append((path.name, words))

    if short:
        print(f"\nUpload refused locally: every knowledge file needs at least {MIN_WORDS} words.")
        for name, words in short:
            print(f"  - {name}: {words} words")
        return 1

    multipart_files = []
    fields = []
    for path in files:
        content = path.read_bytes()
        content_type = "text/markdown" if path.suffix.lower() == ".md" else "text/plain"
        multipart_files.append(("files", path.name, content, content_type))
        fields.append(("categories", CATEGORY))
        fields.append(("names", path.stem))

    print("\nUploading to POST /api/v3/knowledge/upload ...")
    try:
        response = api_request(
            "POST",
            "/api/v3/knowledge/upload",
            fields=fields,
            files=multipart_files,
            timeout=300,
        )
    except ApiError:
        print("\nKnowledge upload failed. Fix the error above, then rerun this script.")
        return 1

    document_ids = response.get("document_ids") if isinstance(response, dict) else None
    if not isinstance(document_ids, list) or not document_ids:
        print("Unexpected upload response:")
        print(response)
        return 1

    duplicates = response.get("duplicates") or []
    print(f"Uploaded {len(document_ids)} document(s).")
    for doc_id in document_ids:
        print(f"  - {doc_id}")
    if duplicates:
        print(f"Duplicates reported: {len(duplicates)}")
        for dup in duplicates:
            print(f"  - {dup}")

    if len(document_ids) != len(files):
        print(f"Warning: sent {len(files)} files but received {len(document_ids)} document_ids.")

    print("\nWaiting for all documents to reach READY ...")
    started = time.time()
    last_status: dict[str, str] = {}
    pending = list(document_ids)
    ready: list[str] = []

    while pending:
        if time.time() - started > POLL_TIMEOUT_SECONDS:
            print(f"\nTimed out after {POLL_TIMEOUT_SECONDS}s waiting for: {pending}")
            return 1

        still_pending = []
        for doc_id in pending:
            try:
                status_payload = api_request("GET", f"/api/v3/knowledge/{doc_id}/status")
            except ApiError:
                print(f"\nStatus check failed for {doc_id}. Fix the error above, then rerun.")
                return 1

            status = str(status_payload.get("status", "UNKNOWN"))
            if last_status.get(doc_id) != status:
                print(f"  [{time.strftime('%H:%M:%S')}] {doc_id}: {status}")
                last_status[doc_id] = status

            if status == "READY":
                ready.append(doc_id)
            elif status == "FAILED":
                print(f"\nDocument {doc_id} FAILED:")
                print(status_payload)
                append_build_log(
                    "Job 2",
                    "Knowledge upload",
                    f"document_ids={','.join(document_ids)}",
                    "FAILED",
                    f"{time.time() - started:.1f}s",
                    f"{doc_id} failed processing",
                )
                return 1
            else:
                still_pending.append(doc_id)

        pending = still_pending
        if pending:
            time.sleep(POLL_INTERVAL_SECONDS)

    duration = time.time() - started
    set_env_value("NUGEN_KNOWLEDGE_IDS", ",".join(document_ids))
    print(f"\nAll {len(ready)} document(s) READY in {duration:.1f}s.")
    print("Saved NUGEN_KNOWLEDGE_IDS to .env.local.")

    append_build_log(
        "Job 2",
        "POST /api/v3/knowledge/upload + status polling",
        f"document_ids={','.join(document_ids)}",
        "READY",
        f"{duration:.1f}s",
        f"{len(files)} files uploaded, {len(ready)} READY, category={CATEGORY}",
    )
    print_next("python3 scripts/03_create_benchmark.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
