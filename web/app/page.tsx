"use client";

import { useState } from "react";

const EXAMPLES = [
  "How do I start a developer ambassador programme from zero?",
  "What metrics should a DevRel team track?",
  "How do I run a hackathon that developers actually finish?",
  "How do I benchmark LLM APIs fairly?",
  "How do I grow a student developer community from 0 to 1,000 members?",
];

const MAX_LENGTH = 1000;

type ChatResponse = {
  answer?: string;
  confidence_score?: number | null;
  usage?: { prompt_tokens?: number; completion_tokens?: number; total_tokens?: number } | null;
  error?: string;
};

export default function Home() {
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [confidence, setConfidence] = useState<number | null>(null);
  const [usage, setUsage] = useState<ChatResponse["usage"]>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function submit(text: string) {
    const trimmed = text.trim();
    if (!trimmed || loading) return;
    setLoading(true);
    setError("");
    setAnswer("");
    setConfidence(null);
    setUsage(null);

    try {
      const res = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: trimmed }),
      });
      const data: ChatResponse = await res.json().catch(() => ({}));
      if (!res.ok) {
        setError(data.error || "The model could not answer right now. Please try again.");
        return;
      }
      setAnswer(data.answer || "");
      setConfidence(data.confidence_score ?? null);
      setUsage(data.usage ?? null);
    } catch {
      setError("Network error. Check your connection and try again.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="page">
      <header className="header">
        <h1>DevRel Expert — aligned on Nugen</h1>
        <p>
          A domain-aligned model trained on Arpan Sinha&apos;s developer relations and community writing.
        </p>
      </header>

      <section className="card">
        <div className="examples" aria-label="Example questions">
          {EXAMPLES.map((example) => (
            <button
              key={example}
              type="button"
              className="example"
              disabled={loading}
              onClick={() => {
                setQuestion(example);
                submit(example);
              }}
            >
              {example}
            </button>
          ))}
        </div>

        <form
          className="form"
          onSubmit={(event) => {
            event.preventDefault();
            submit(question);
          }}
        >
          <textarea
            value={question}
            maxLength={MAX_LENGTH}
            placeholder="Ask about ambassador programmes, hackathons, community building, or benchmarking LLM APIs..."
            onChange={(event) => setQuestion(event.target.value)}
            disabled={loading}
            aria-label="Your question"
          />
          <div className="row">
            <span className="counter">
              {question.length}/{MAX_LENGTH}
            </span>
            <button className="ask" type="submit" disabled={loading || !question.trim()}>
              {loading ? "Thinking..." : "Ask"}
            </button>
          </div>
        </form>

        {loading && <p className="loading">The model is thinking. This can take a few seconds.</p>}
        {error && <div className="error">{error}</div>}

        {answer && (
          <div className="answer">
            <h2>Answer</h2>
            <div className="answer-text">{answer}</div>
            {(confidence !== null || usage) && (
              <div className="meta">
                {confidence !== null && <span>Confidence: {confidence}</span>}
                {confidence !== null && usage && <span> · </span>}
                {usage && (
                  <span>
                    Tokens: {usage.prompt_tokens ?? "?"} prompt / {usage.completion_tokens ?? "?"} completion
                  </span>
                )}
              </div>
            )}
          </div>
        )}
      </section>

      <footer className="footer">
        Built by Arpan Sinha on the Nugen API — knowledge → benchmark → alignment → deployment
        <br />
        <a href="https://github.com/arpansinhaaaa/NuGen-BenchMark-Test" target="_blank" rel="noreferrer">
          GitHub repo
        </a>
      </footer>
    </main>
  );
}
