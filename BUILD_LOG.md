# Build Log — NuGen DevRel Expert

Append-only log of every ID, timestamp, status change, score, failure, and fix. This file becomes blog material.

Format: `timestamp (IST) | job | action | IDs | status | duration | notes`

## 2026-12-30

- 2026-12-30 | Job 0 | Read Nugen docs (llms.txt, AGENTS.md, SKILL.md, endpoints.md, endpoint pages). OpenAPI 26.12.22, agent docs 2026.12.1. | — | done | — | Confirmed endpoint shapes and constraints: knowledge files >= 500 words, benchmark upload JSON format, alignment status READY, auto-align is Enterprise only, deploy 5-15 min, chat completions default stream=true.
- 2026-12-30 | Job 0 | Scaffolded PLAN.md, .env.example, .env.local, .gitignore, BUILD_LOG.md. | — | done | — | Waiting on Arpan to paste NUGEN_API_KEY into .env.local.
- 2026-12-30 12:54:10 IST | Job 1 | GET /api/v3/models/base | base_model=Qwen/Qwen2.5-0.5B-Instruct | ok | - | 20 base models listed; 10 alignment-ready text models
- 2026-12-30 12:54:10 IST | Job 1 | First key check failed with Cloudflare 1010 (403, browser signature banned) | - | fixed | - | Cause: Python urllib default User-Agent blocked. Fix: added explicit User-Agent header in scripts/_env.py. Retried once and succeeded.
