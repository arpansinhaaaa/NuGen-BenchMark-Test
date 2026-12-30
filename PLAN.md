# NuGen DevRel Expert — Build Plan

Owner: Arpan Sinha
Date: 2026-12-30
Status: Active
Repo root: this folder (`NuGen`)

## 1. Goal and deliverable

Build a public, hands-on project on the Nugen API for the Nugen Developer Relations Engineer application.

One-line deliverable: a domain-aligned "DevRel Expert" model aligned on Arpan's own DevRel and community writing, deployed on Nugen, with a CLI, a small chat UI, a cookbook-style README, and an honest base-vs-aligned evaluation report.

What it proves:
- Hands-on Nugen API usage: knowledge -> benchmark -> alignment -> deployment -> inference -> evaluation.
- DevRel skills: cookbook, docs, evaluation report, public writing.
- Real domain expertise instead of a generic chatbot demo.

## 2. Verified API facts (checked 2026-12-30)

Sources: https://docs.nugen.in/llms.txt, https://nugen.in/AGENTS.md, https://nugen.in/skills/nugen/SKILL.md, https://nugen.in/skills/nugen/references/endpoints.md, and the individual endpoint pages. OpenAPI version 26.12.22, agent docs version 2026.12.1.

- Base URL: `https://api.nugen.in`
- Auth: `Authorization: Bearer <NUGEN_API_KEY>`
- Key creation: https://platform.nugen.in/api-keys
- Python SDK: `pip install nugen-sdk` (2026.12.1)
- TypeScript SDK: `npm install @nugen-in/sdk` (2026.12.1)
- Inference capture is OFF by default. Do not turn it on without Arpan's approval.

### Endpoint map

| Step | Method and path | Request | Response / notes |
|---|---|---|---|
| List base models | `GET /api/v3/models/base` | query: `alignment_ready`, `inference_ready`, `type`, `limit`, `offset` | list of base models; use to pick the alignment base model |
| Upload knowledge | `POST /api/v3/knowledge/upload` | multipart: `files` (list), optional `categories`, `names` | `{document_ids: [...]}`; each file must be plain text and at least 500 words, else 400 for the whole upload; max 100 MB per file |
| Knowledge status | `GET /api/v3/knowledge/{document_id}/status` | path id | poll until `READY` |
| Upload benchmark | `POST /api/v3/benchmarks/upload` | multipart: `file` (JSON), `benchmark_name`, `document_id`, optional `description` | `{benchmark_id, benchmark_name, status, samples, n_samples}`; JSON is an array of `{sample_num, instruction, response}` |
| Generate benchmark (optional) | `POST /api/v3/benchmarks/create` | JSON: `{document_ids, n_samples, benchmark_name}` | `{benchmark_id, status: QUEUED}`; poll `/benchmarks/{id}/status` |
| Create alignment | `POST /api/v3/alignment-projects/create` | JSON: `{alignment_name, base_model_id, document_ids, benchmark_id, description}` | `{alignment_id, status: QUEUED}` |
| Alignment status | `GET /api/v3/alignment-projects/{alignment_id}/status` | path id | poll until `READY` (or `COMPLETED`); handle `FAILED`; read `model_id` from status or `GET /alignment-projects/{id}` |
| Auto-align | `POST /api/v3/alignment-projects/{alignment_id}/auto-align` | JSON: `{target_score, benchmark_id, ...}` | Enterprise Edition only; request is recorded and the team follows up. Skip for developer edition |
| Deploy model | `POST /api/v3/models/{model_id}/deployment` | path id | `{model_id}`; async, 5-15 min; model must be `UNDEPLOYED` |
| Deployment status | `GET /api/v3/models/{model_id}/deployment/status` | path id | poll until deployed; on `FAILED` read `result.error` |
| List aligned models | `GET /api/v3/models/aligned` | query: `deployment_status`, `base_model_id`, `limit`, `offset` | list of aligned models |
| Chat completions | `POST /api/v3/inference/chat/completions` | JSON: `{model, messages, max_tokens, temperature, stream: false}` | `choices[0].message.content`, `usage`, optional `confidence_score` (0-100 on aligned models) |
| Create evaluation | `POST /api/v3/evaluations/create` | JSON: `{model_id, benchmark_id, baseline_model_id, evaluation_name}` | comparison mode when `baseline_model_id` is set; async |
| Evaluation status | `GET /api/v3/evaluations/{evaluation_id}/status` | path id | poll until complete |
| Evaluation results | `GET /api/v3/evaluations/{evaluation_id}/results` | path id | `metrics` (single) or `model`, `baseline`, `comparison` (comparison mode) |

### Constraints and gotchas from the docs

- Knowledge files: plain text only on the developer edition; each file needs at least 500 words or the whole upload is refused with 400 naming every short file. Script 02 must pre-check word counts before uploading.
- Benchmark upload: requires one `document_id`; the JSON file is an array of `{sample_num, instruction, response}`. The docs list the form field as `benchmark_name` but the example form uses `name`. Verify at runtime: send `benchmark_name` first, fall back to `name` if the API rejects it, and log which one worked.
- Alignment status: docs say the project is `READY` when train-time alignment finishes (not `COMPLETED`). Poll for `READY`, `COMPLETED`, or `FAILED`.
- Auto-align is Enterprise Edition only. Do not depend on it.
- Deployment is asynchronous and can take 5-15 minutes. Poll deployment status; do not assume instant readiness.
- Chat completions default to `stream: true`. Always send `stream: false` for the CLI and the web API route.
- Evaluation comparison mode: pass the aligned model as `model_id` and the base model as `baseline_model_id` (base model id can be a Hugging Face id such as `Qwen/Qwen2.5-0.5B-Instruct`).
- IDs are opaque strings. Store them exactly as returned.
- Inference capture stays off unless Arpan approves turning it on.

## 3. Environment and working rules

- Sandbox network is restricted: the agent cannot call `api.nugen.in` or install packages from the sandbox. Scripts are written and statically checked here; Arpan runs the API steps on his machine where network works.
- Secrets live only in `.env.local` (gitignored). Never hard-code keys, never paste keys in chat, never commit `.env*` except `.env.example`.
- The agent does not push to GitHub. After every job the agent gives Arpan the exact `git add`, `git commit`, and `git push` commands.
- Every API failure prints the exact HTTP status code and response body, then retries once after the cause is fixed. No silent error swallowing.
- Every step verifies its result (IDs returned, status READY, deployed model answers) before moving on.
- `BUILD_LOG.md` records every ID, timestamp, status change, score, and failure/fix. It becomes blog material.
- Ask Arpan only for: (1) the Nugen API key in `.env.local`, (2) which knowledge files to use if unclear, (3) approval before publishing anything public under his name.

## 4. Repo layout

```
NuGen/
├── PLAN.md                    # this file
├── README.md                  # cookbook-style guide
├── BUILD_LOG.md               # IDs, timestamps, scores, failures + fixes
├── .env.example               # empty variable names only
├── .env.local                 # real key, gitignored, never committed
├── .gitignore
├── knowledge/                 # Arpan's public-safe source docs (>= 500 words each)
│   ├── ambassador-playbook.md
│   ├── hackathon-playbook.md
│   ├── sarvam-benchmarking.md
│   └── community-building.md
├── scripts/
│   ├── _env.py                # loads .env.local, shared HTTP helper
│   ├── 01_check_key.py        # list base models, print them
│   ├── 02_upload_knowledge.py # upload knowledge/, wait READY, save IDs
│   ├── 03_create_benchmark.py # upload curated benchmark JSON, save ID
│   ├── 04_align.py            # create alignment project, poll status
│   ├── 05_deploy.py           # deploy aligned model, poll, save model ID
│   ├── 06_evaluate.py         # base vs aligned comparison, save report
│   └── 07_chat_cli.py         # terminal chat with deployed model
├── eval/
│   ├── benchmark-questions.json  # upload format: [{sample_num, instruction, response}]
│   ├── benchmark-questions.md    # human-readable copy with categories and criteria
│   └── results.md                # base vs aligned scores + real examples + limits
└── web/                          # Next.js chat UI, deploy to Vercel
    ├── app/page.tsx
    ├── app/api/chat/route.ts     # server-side route holds the key
    └── ...
```

## 5. Jobs and acceptance criteria

### Job 0 — Scaffold and env (this job)
- Create `PLAN.md`, `.env.example`, `.env.local`, `.gitignore`, `BUILD_LOG.md`.
- Arpan pastes `NUGEN_API_KEY` into `.env.local`.
- Done when: files exist, `.env.local` is gitignored, first local commit is made, push commands are handed to Arpan.

### Job 1 — Key check and base model discovery
- `scripts/_env.py`: load `.env.local` from repo root, expose `api_request()` that prints status + body on error, retries once.
- `scripts/01_check_key.py`: `GET /api/v3/models/base?alignment_ready=true&limit=50`, print a table of id, type, context, alignment/inference readiness.
- Pick the smallest/fastest alignment-ready text base model and record it in `.env.local` as `NUGEN_BASE_MODEL_ID`.
- Done when: script prints base models and `NUGEN_BASE_MODEL_ID` is set.

### Job 2 — Knowledge prep and upload
- Draft 4-8 clean markdown files in `knowledge/`, each at least 500 words, one topic per file, concrete numbers and steps.
- Public-safe only. No keys, private emails, phone numbers, Mobrio internal material, or unapproved content. Mark anything drafted from public sources as `DRAFT — needs Arpan review`.
- `scripts/02_upload_knowledge.py`: pre-check word counts, upload all files in one multipart request with categories, poll each `document_id` until `READY`, save IDs to `.env.local` and `BUILD_LOG.md`.
- Done when: all knowledge items are `READY` and IDs are logged.

### Job 3 — Benchmark design and upload
- 50 prompts: 15 factual recall, 20 scenario/advice, 10 comparison/reasoning, 5 out-of-scope edge cases.
- Each sample has `sample_num`, `instruction`, and a concrete `response` with expected facts and success criteria.
- Save `eval/benchmark-questions.json` (upload format) and `eval/benchmark-questions.md` (human-readable with category and criteria).
- `scripts/03_create_benchmark.py`: upload the JSON with `benchmark_name` (fallback `name`), `document_id` (first knowledge ID), `description`; verify `n_samples == 50` and status `READY`; save `NUGEN_BENCHMARK_ID`.
- Done when: benchmark ID logged, 50 samples confirmed, human copy saved.

### Job 4 — Alignment run
- `scripts/04_align.py`: `POST /api/v3/alignment-projects/create` with `alignment_name`, `base_model_id`, all `document_ids`, `benchmark_id`, `description`.
- Poll `/alignment-projects/{id}/status` every 30-60 s; log every status change with timestamp to `BUILD_LOG.md`.
- On `READY`/`COMPLETED`, capture `model_id` and duration. On `FAILED`, print exact error, fix, retry once.
- Budget guardrail: max 2 alignment runs without asking Arpan. Check pricing/credits first and report before run #2.
- Done when: alignment finished, `model_id` and duration logged.

### Job 5 — Deploy and CLI chat
- `scripts/05_deploy.py`: `POST /api/v3/models/{model_id}/deployment`, poll `/deployment/status` until deployed (5-15 min), save `NUGEN_MODEL_ID` to `.env.local`.
- `scripts/07_chat_cli.py`: interactive terminal chat using `POST /api/v3/inference/chat/completions` with `stream: false`; print answer, usage, and `confidence_score` when present.
- Test with the 5 example questions in section 1 of the original brief plus 5 benchmark questions; paste real outputs into `BUILD_LOG.md`.
- Done when: CLI answers sensibly and outputs are logged.

### Job 6 — Evaluation (base vs aligned)
- `scripts/06_evaluate.py`: `POST /api/v3/evaluations/create` in comparison mode (`model_id` = aligned, `baseline_model_id` = base, `benchmark_id`), poll status, fetch results.
- Also run 5-10 direct side-by-side chat prompts (base vs aligned) to capture real answer examples.
- Write `eval/results.md`: overall scores, per-category scores, 3 aligned wins, 2 remaining failures, latency feel, credits/cost if visible, mandatory honest limits section.
- Done when: `eval/results.md` has real scores and real examples, no invented numbers.

### Job 7 — Chat UI
- Next.js App Router in `web/`. Single page, title "DevRel Expert — aligned on Nugen".
- Elements: question input, answer area, 4-5 clickable example questions, footer with attribution and GitHub repo link.
- `app/api/chat/route.ts` calls Nugen server-side; `NUGEN_API_KEY` and `NUGEN_MODEL_ID` are Vercel env vars, never exposed to the browser.
- Loading state, timeout message, "model warming up / try again" error handling, no raw stack traces. Cap input length; simple per-IP throttle if easy.
- Verify at 390px width; no horizontal overflow.
- Deploy to Vercel; verify the live URL answers a real question.
- Done when: live URL works on mobile and desktop, key not exposed.

### Job 8 — README cookbook, blog draft, handover
- `README.md`: what it is, live demo link, architecture diagram (mermaid), prerequisites, step-by-step 01->07 with expected output, benchmark design, results link, what worked / what didn't, how to adapt to your own domain, links.
- Blog draft (800-1,200 words) for Arpan review: "I aligned a DevRel expert model on Nugen — here's what happened". Real numbers only.
- Handover: live demo URL, repo URL, blog draft, headline base-vs-aligned score, 2-3 lines for the cover letter and CMO email, blockers.
- Done when: all acceptance criteria below are true.

## 6. Knowledge base plan

Include (public-safe, Arpan's own writing):
- Ambassador program playbook and notes.
- Hackathon playbook and BuildTrail public description.
- Sarvam benchmarking blog (6 models, 12 prompts, 72 calls methodology and findings).
- Community building: GDG on Campus MAKAUT 0 -> 1,200 members, 11 events; Friends of Figma partnerships.
- DevRel metrics and content strategy notes if available.
- Public portfolio text (mrsinhaaaa.in) for "about Arpan" questions, optional.

Exclude:
- API keys, `.env` files, passwords, tokens, invite links.
- Private emails, phone numbers, other people's personal data.
- Mobrio internal or confidential material, unreleased product details.
- Anything Arpan has not approved for public use.
- Wholesale copied third-party text.

Rules: 4-8 files, one topic per file, at least 500 words each, concrete numbers/steps/opinions. If a file is missing, ask Arpan or draft from public material and mark `DRAFT — needs Arpan review`.

## 7. Benchmark design

- 50 prompts total: 15 factual recall, 20 scenario/advice, 10 comparison/reasoning, 5 out-of-scope edge cases.
- Out-of-scope prompts should test that the model politely stays in domain or admits limits.
- Each sample: `sample_num`, `instruction`, `response` (expected answer with key facts and success criteria).
- Human-readable copy in `eval/benchmark-questions.md` with category and criteria.
- If Nugen benchmark generation is used, review and edit at least 10 prompts manually; do not blindly accept generated output.

## 8. Alignment plan

- Base model: smallest/fastest alignment-ready text model from `GET /api/v3/models/base` (docs example: `Qwen/Qwen2.5-0.5B-Instruct`). Speed over size.
- One alignment project with all knowledge IDs and the benchmark ID.
- Poll and log every status change with timestamps.
- No auto-align (Enterprise only).
- Max 2 alignment runs without asking Arpan; check credits/pricing before run #2.

## 9. Deployment and inference plan

- Deploy the aligned model, poll deployment status, save `NUGEN_MODEL_ID`.
- CLI first, then web UI.
- Chat request: `stream: false`, `max_tokens` capped, `temperature` moderate (0.3-0.7).
- Show `confidence_score` in CLI and UI when present.
- Handle errors: loading, timeout, warming up, retry.

## 10. Web UI plan

- Next.js App Router, single page, clean and fast.
- Server-side API route holds the key; browser never sees `NUGEN_API_KEY`.
- Example questions: the 5 from the brief.
- Footer: "Built by Arpan Sinha on the Nugen API — knowledge -> benchmark -> alignment -> deployment" plus GitHub link.
- Mobile check at 390px.
- Vercel env vars: `NUGEN_API_KEY`, `NUGEN_MODEL_ID`.

## 11. Evaluation plan

- Comparison evaluation via `POST /api/v3/evaluations/create` with `model_id` (aligned) and `baseline_model_id` (base).
- Report overall and per-category scores, 3 aligned wins, 2 remaining failures, latency feel, cost/credits if visible.
- Mandatory honest limits section.
- No fabricated scores, outputs, or screenshots.

## 12. BUILD_LOG.md format

Each entry: timestamp (IST), job, action, ID(s), status, duration, score, failure and fix. Keep it append-only.

## 13. Acceptance criteria (done = all true)

- [ ] `01_check_key.py` lists base models successfully.
- [ ] Knowledge uploaded, all items READY, IDs logged.
- [ ] Benchmark created (50 prompts), ID logged, human copy saved.
- [ ] Alignment finished, ID and duration logged.
- [ ] Model deployed, model ID saved in `.env.local` (not git).
- [ ] CLI chat answers 5 example questions sensibly.
- [ ] Live web UI answers real questions, works on mobile, no key exposed.
- [ ] `eval/results.md` has base vs aligned scores, real examples, limits.
- [ ] README cookbook lets a stranger reproduce it step by step.
- [ ] Blog draft ready for Arpan review.
- [ ] No secrets in git history (check before first push).
- [ ] Arpan has: live demo URL, GitHub repo URL, blog draft, 3-line summary.

## 14. Risks and unknowns

- Nugen pricing/credits for alignment and inference: check before alignment run and report to Arpan.
- Alignment duration: unknown; start early, poll, build UI/README while waiting.
- SDK method names: verify against installed package and docs; do not guess.
- Benchmark upload field name (`benchmark_name` vs `name`): verify at runtime.
- Alignment status field names and where `model_id` appears: verify from the first status response and log the raw JSON.
- Inference endpoint shape: confirmed chat completions; still verify `confidence_score` presence.
- Sandbox has no network: API steps run on Arpan's machine.

## 15. What I need from Arpan

1. Paste `NUGEN_API_KEY` into `.env.local` (never in chat).
2. Source material for the knowledge files (or approval to draft from public writing and mark as DRAFT).
3. Approval before publishing anything public under his name.
4. Confirmation of credits/pricing before the alignment run.

## 16. GitHub workflow

The agent never pushes. After each job, the agent gives Arpan:

```bash
cd "/Users/arpan/Desktop/NewProject/NuGen "
git add -A
git commit -m "<job message>"
git push -u origin main
```

First push only (after Arpan creates the empty GitHub repo):

```bash
cd "/Users/arpan/Desktop/NewProject/NuGen "
git remote add origin <repo-url>
git push -u origin main
```
