import { NextRequest, NextResponse } from "next/server";

const API_URL = "https://api.nugen.in/api/v3/inference/chat/completions";
const MAX_QUESTION_LENGTH = 1000;
const RATE_LIMIT_WINDOW_MS = 60_000;
const RATE_LIMIT_MAX = 10;
const REQUEST_TIMEOUT_MS = 60_000;

const SYSTEM_PROMPT =
  "You are the DevRel Expert, a domain-aligned assistant trained on Arpan Sinha's " +
  "developer relations and community writing. Answer questions about ambassador " +
  "programmes, hackathons, community building, developer marketing, and benchmarking " +
  "LLM APIs. Be concrete, use real numbers from the knowledge, and say when a question " +
  "is outside your domain.";

const hits = new Map<string, number[]>();

function rateLimited(ip: string): boolean {
  const now = Date.now();
  const recent = (hits.get(ip) || []).filter((time) => now - time < RATE_LIMIT_WINDOW_MS);
  if (recent.length >= RATE_LIMIT_MAX) {
    hits.set(ip, recent);
    return true;
  }
  recent.push(now);
  hits.set(ip, recent);
  return false;
}

export async function POST(req: NextRequest) {
  const apiKey = process.env.NUGEN_API_KEY;
  const modelId = process.env.NUGEN_MODEL_ID;
  if (!apiKey || !modelId) {
    return NextResponse.json(
      { error: "Server is not configured. Missing NUGEN_API_KEY or NUGEN_MODEL_ID." },
      { status: 500 },
    );
  }

  const ip = req.headers.get("x-forwarded-for")?.split(",")[0]?.trim() || "unknown";
  if (rateLimited(ip)) {
    return NextResponse.json(
      { error: "Too many requests. Please wait a minute and try again." },
      { status: 429 },
    );
  }

  let body: { question?: unknown };
  try {
    body = await req.json();
  } catch {
    return NextResponse.json({ error: "Invalid request body." }, { status: 400 });
  }

  const question = typeof body.question === "string" ? body.question.trim() : "";
  if (!question) {
    return NextResponse.json({ error: "Please enter a question." }, { status: 400 });
  }
  if (question.length > MAX_QUESTION_LENGTH) {
    return NextResponse.json(
      { error: `Question is too long. Keep it under ${MAX_QUESTION_LENGTH} characters.` },
      { status: 400 },
    );
  }

  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), REQUEST_TIMEOUT_MS);

  try {
    const res = await fetch(API_URL, {
      method: "POST",
      headers: {
        Authorization: `Bearer ${apiKey}`,
        "Content-Type": "application/json",
        Accept: "application/json",
        "User-Agent": "nugen-devrel-expert-web/1.0",
      },
      body: JSON.stringify({
        model: modelId,
        messages: [
          { role: "system", content: SYSTEM_PROMPT },
          { role: "user", content: question },
        ],
        max_tokens: 900,
        temperature: 0.4,
        stream: false,
      }),
      signal: controller.signal,
    });

    const text = await res.text();
    if (!res.ok) {
      console.error(`Nugen API error ${res.status}: ${text}`);
      return NextResponse.json(
        { error: "The model could not answer right now. Please try again." },
        { status: 502 },
      );
    }

    const data = JSON.parse(text);
    const answer = data?.choices?.[0]?.message?.content?.trim() || "";
    if (!answer) {
      return NextResponse.json(
        { error: "The model returned an empty answer. Please try again." },
        { status: 502 },
      );
    }

    return NextResponse.json({
      answer,
      confidence_score: data?.confidence_score ?? null,
      usage: data?.usage ?? null,
    });
  } catch (err) {
    if (err instanceof Error && err.name === "AbortError") {
      return NextResponse.json(
        { error: "The model is warming up or taking too long. Please try again." },
        { status: 504 },
      );
    }
    console.error("Chat route error:", err);
    return NextResponse.json({ error: "Something went wrong. Please try again." }, { status: 500 });
  } finally {
    clearTimeout(timeout);
  }
}
