#!/usr/bin/env python3
"""Job 5: terminal chat with the deployed DevRel Expert model.

Usage:
    python3 scripts/07_chat_cli.py
    python3 scripts/07_chat_cli.py --ask "How do I start a developer ambassador programme?"
"""

from __future__ import annotations

import argparse
import sys

from _env import ApiError, api_request, get_env, require_api_key

SYSTEM_PROMPT = (
    "You are the DevRel Expert, a domain-aligned assistant trained on Arpan Sinha's "
    "developer relations and community writing. Answer questions about ambassador "
    "programmes, hackathons, community building, developer marketing, and benchmarking "
    "LLM APIs. Be concrete, use real numbers from the knowledge, and say when a question "
    "is outside your domain."
)


def ask(question: str) -> int:
    model_id = get_env("NUGEN_MODEL_ID")
    if not model_id:
        print("NUGEN_MODEL_ID is empty. Run scripts/05_deploy.py first.")
        return 1

    payload = {
        "model": model_id,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": question},
        ],
        "max_tokens": 900,
        "temperature": 0.4,
        "stream": False,
    }
    try:
        response = api_request("POST", "/api/v3/inference/chat/completions", json_body=payload, timeout=180)
    except ApiError:
        print("\nChat request failed. Check the error above and try again.")
        return 1

    choices = response.get("choices") if isinstance(response, dict) else None
    if not choices:
        print("Unexpected chat response:")
        print(response)
        return 1

    answer = choices[0].get("message", {}).get("content", "").strip()
    print(answer)

    usage = response.get("usage") or {}
    confidence = response.get("confidence_score")
    meta = []
    if usage:
        meta.append(
            f"tokens: prompt={usage.get('prompt_tokens')} completion={usage.get('completion_tokens')} total={usage.get('total_tokens')}"
        )
    if confidence is not None:
        meta.append(f"confidence: {confidence}")
    if meta:
        print("\n[" + " | ".join(meta) + "]")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Chat with the deployed DevRel Expert model.")
    parser.add_argument("--ask", metavar="QUESTION", help="Ask one question and exit.")
    args = parser.parse_args()

    require_api_key()

    if args.ask:
        return ask(args.ask)

    print("DevRel Expert — aligned on Nugen. Type 'exit' or press Ctrl-C to quit.\n")
    while True:
        try:
            question = input("you> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nbye")
            return 0
        if not question:
            continue
        if question.lower() in {"exit", "quit", "q"}:
            print("bye")
            return 0
        print("\nexpert> ", end="")
        ask(question)
        print()


if __name__ == "__main__":
    sys.exit(main())
