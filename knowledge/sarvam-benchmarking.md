# Benchmarking LLM APIs Fairly — Bhasha Bench Case Study

> DRAFT — needs Arpan review. Drafted from Arpan Sinha's public writing at https://www.mrsinhaaaa.in/blog/sarvam-token-factory-blog (November 25, 2026) and https://www.mrsinhaaaa.in/blog/bhasha-bench-case-study (November 30, 2026).

## Why benchmark instead of trusting the docs

The docs tell you which model to pick in one line: Indian languages use `sarvam-105b`, coding and agents use `glm5.3`, lowest cost uses `glm5.3-flash`. That line is a guess dressed as a recommendation. It tells you what a model was built for, not what it does to a Hindi question from a user in Patna at 9 pm.

So Arpan Sinha built Bhasha Bench: twelve prompts in Hindi, Tamil, Bengali and Hinglish, sent to all six serverless models on Sarvam Token Factory, with every answer measured on the four things a developer actually chooses on: did it keep the script, how fast did the first token arrive, what did it cost in rupees, and did it follow the instruction.

The run: 72 calls, ₹3.72, zero errors. The cheapest answer in the table also followed instructions better than the most expensive one. That was not the result the experiment was designed for.

## What Bhasha Bench is, and what it is not

Bhasha Bench is a harness that sends a fixed prompt set to six models, records one JSON row per call, and turns those rows into a one-page leaderboard. Deterministic metrics, append-only data, no server, no database, no login.

It is not a benchmark you can quote at a conference. It is n=1 per cell: one call per prompt per model, so it measures a sample, not a distribution. The site says so above the table, not in a footnote. The design principle: publish a small honest measurement rather than a large one you cannot defend.

The harness is a small Python package with three dependencies, no framework, and 117 tests that run with no network and no API key.

## The 72-call run

Run `2026-11-21T165953`: twelve prompts, six models, 72 calls, zero errors, ₹3.72 total.

| Model | Script fidelity | TTFT p50 | ₹ per answer | Constraints met | Correct |
| --- | --- | --- | --- | --- | --- |
| `sarvam-105b` | 93.7% | 4,804 ms | ₹0.0255 | 12/12 | 4/4 |
| `sarvam-105b-conversations` | 97.7% | 786 ms | ₹0.0040 | 11/12 | 3/4 |
| `glm5.3` | 95.4% | 2,125 ms | ₹0.1769 | 7/12 | 4/4 |
| `glm5.3-flash` | 94.6% | 3,062 ms | ₹0.0181 | 6/12 | 3/4 |
| `gemma4` | 96.4% | 2,245 ms | ₹0.0632 | 6/12 | 2/4 |
| `deepseekv4.1-flash-1017` | 96.6% | 2,536 ms | ₹0.0221 | 11/12 | 3/4 |

Script fidelity is measured as the share of an answer's letters that fall inside the requested Unicode block: Devanagari U+0900-097F, Tamil U+0B80-0BFF, Bengali U+0980-09FF, or Latin A-Z. A small lexicon of English function words draws the line between romanised Hindi and English, because Unicode blocks alone cannot.

Correctness is checked only on the four prompts that declare an expected value, and it is strict on form: the value must appear in its two-decimal shape. Four answers wrote `১৭২.৫০` in Bengali digits or `172.5`, and counted as incorrect even though the arithmetic was right. That was left in, because the format a model chooses is itself a finding about the model.

## Four decisions that made the numbers worth reading

1. **The experiment is the prompt set, not the code.** Twelve prompts: three Hindi in Devanagari, three Tamil, three Bengali, three Hinglish in Latin script. Two are traps. One is a Devanagari question that demands a Hinglish answer in Roman script; another is a Roman-script Hinglish question that demands Devanagari. Script switching is where models fail visibly, so the prompt set goes looking for it on purpose. Every run records a hash of the prompt file, and the build step refuses a run whose hash does not match.
2. **Grade only what a script can grade.** No model judges another model. Constraints are checked mechanically: sentence counts, a three-point count, a forbidden script, exact line counts, a required mention, and an expected value where one exists. Sentences split on the danda, full stop, question mark and newline, with a two-character floor, which means a decimal like `172.50` splits into two fragments and counts as two sentences. That edge is documented instead of hidden.
3. **Prices live in one dated file.** `bench/registry.py` is the only place a model ID or a rupee figure appears, and each entry carries the URL it was read from and the date. Cost per call is computed from the API's own `usage` block times those prices, arithmetic rather than an estimate. When a response comes back without usage, the row stores nulls and the table shows n/a. A guessed cost is worse than a missing one.
4. **A failure is a row, not a gap.** A 429 or 503 retries with exponential backoff, up to four attempts, honouring `Retry-After`; the row records `attempts` and `retried`. A 402 or 403 stops the run and keeps the rows that exist. Either way the cell shows a code, never a silent dash. A model that errors under fan-out is a finding.

## What the run said

`glm5.3` was 7x the price of `sarvam-105b` per answer and 44x the price of `sarvam-105b-conversations`. It got the arithmetic right on all four checkable prompts, and still lost seven of twelve instruction checks. It knew the answer. It ignored the shape that was asked for. `glm5.3` alone was 57% of the run's total cost.

Meanwhile the cheapest model in the table, `sarvam-105b-conversations` at 0.4 paise an answer, met 11 of 12 constraints. `sarvam-105b` cleared both columns outright at 12/12 and 4/4 for 2.55 paise an answer.

The column expected to be the story was flat. All six models landed between 93.7% and 97.7% on script fidelity. The honest reading is narrow: on this prompt set, at this length, none of the six models collapsed into romanised Hindi or drifted into English. Serving open-weight models for Indic input is not where Token Factory is weak. The story moved to the two columns that did separate them: instruction-following and cost.

## Limits and what to change in v2

- **n=1 per cell.** One call per prompt per model measures a sample, not a distribution.
- **Latency is directional.** Time to first token on `sarvam-105b` is high because thinking is on by default there, and the first visible token waits for the thinking. The conversations variant, which never thinks, returned its first token in 786 ms against 4,804 ms. A re-run of the identical prompt set an hour later moved several models' p50 by more than a second. At n=1, latency is a comparison between models under identical conditions, not a promise about production.
- **Two answers hit the token cap.** `sarvam-105b` hit `finish_reason: "length"` on the Tamil and Bengali arithmetic prompts at `max_tokens=1500`. That is a parameter choice colliding with a documented behaviour: thinking tokens count toward `max_tokens`. Sarvam's own docs warn about this and suggest raising the limit or turning thinking off.
- **Introductory pricing.** `sarvam-105b`, `sarvam-105b-conversations` and `deepseekv4.1-flash-1017` are on introductory pricing through the end of 2026. When that ends, the rupee column changes, and possibly the order of the table.
- **Provisioned throughput models** (DeepSeek V4 Pro, Kimi K3.1 Pro, Qwen 3.8 27B, Clef, EmbeddingGemma 2) need capacity enabled per organisation, so any leaderboard that mixes them with serverless models is comparing two different products.
- **Vendor numbers are vendor numbers.** 0.2 s first token, 0.40 s for Gemma 4, 95.7% cache hit rate: Sarvam measuring Sarvam on its own infrastructure. Useful as a direction, not as a contract.
- **v2 changes**: three runs per cell instead of one, a monthly re-run, and a second prompt set in a domain that is not retail arithmetic and library summaries. Every prompt in v1 is polite, short and unambiguous, which flatters every model on the list.

## What was wrong before the run

The PRD projected ₹9.64 for a full run and a 30x cost gap between the flagship and the cheapest model. The measured run cost ₹3.72, and the gap to `sarvam-105b` was 6.9x. Both errors came from the same habit: pricing a per-answer cost from an imagined answer length. The real answer length is whatever the model decides, and reasoning models decide differently. Compute cost from the `usage` block instead of estimating it.

## Token Factory facts worth knowing

Sarvam Token Factory opened to everyone on 16 November 2026. It is an inference stack running on GPU clusters in India, serving Sarvam's own model and a set of open-weight models behind one OpenAI-compatible API. One key, one base URL, one credit balance, one rate-limit scheme.

- Rate limits: 50 requests per minute for most models and 60 for the Sarvam ones on pay-as-you-go, enforced per account on a refilling bucket. The benchmark runs three calls in flight instead of thirty.
- Reasoning: `reasoning_effort` takes `low`, `high` or `max` on reasoning models (plus `medium` on some). Defaults differ per model: `max` on `glm5.3`, `high` on `glm5.3-flash` and `deepseekv4.1-flash-1017`, `low` on `sarvam-105b`, and nothing on `gemma4` unless asked.
- The trace comes back in `message.reasoning_content`, and reasoning tokens are billed as output and count against `max_tokens`. A request with `max_tokens: 300` to a model that thinks in paragraphs can spend the whole budget on thinking and return `finish_reason: "length"` with empty `content`. Fix: a generous `max_tokens` or `reasoning_effort: "none"` where supported.
- `stream_options: {"include_usage": true}` is not optional if you care about cost. Without it, the final chunk carries no `usage` block and token counts become a guess.
- The framing: "Sarvam Token Factory is a guitar, and the models are the strings you change while you play." One instrument, six strings, no reason to buy a second guitar.

## How to benchmark an LLM API fairly

1. Pick the four metrics a developer actually chooses on: quality, script or format fidelity, latency, and cost per answer.
2. Write prompts from your own users' real questions, not from a generic leaderboard. Include traps that test the failure mode you care about.
3. Grade mechanically where you can. Do not let a model judge another model unless you have no alternative, and say so when you do.
4. Compute cost from the API's `usage` block, never from an imagined answer length.
5. Record failures as rows with status codes and retry counts, not as missing data.
6. State n, pricing dates, and vendor claims openly. Publish the limits above the table, not in a footnote.
7. Run it on your own users: replace the twelve prompts with twelve from your product and run it. The number you get will be about your users, not about a leaderboard.
