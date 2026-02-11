"use client";

import { useState } from "react";

import type { ChatResponse } from "../../lib/api";
import { chat as chatApi } from "../../lib/api";

export default function ChatPage() {
  const [query, setQuery] = useState("Is INR 50k fair for a 2BHK in Mumbai?");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<ChatResponse | null>(null);

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setResult(null);

    const q = query.trim();
    if (!q) {
      setError("Query is required");
      return;
    }

    setLoading(true);
    try {
      const r = await chatApi(q);
      setResult(r);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Request failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <>
      <section className="hero">
        <h1>RAG chat</h1>
        <p>Ask natural-language rental questions grounded in the dataset’s insight documents.</p>
      </section>

      <section className="split" style={{ marginTop: 16 }}>
        <div className="card">
          <h2>Ask a question</h2>
          <p className="muted">Tip: mention city/locality + BHK + budget for best answers.</p>

          <form onSubmit={onSubmit} style={{ marginTop: 14 }}>
            <label>Query</label>
            <textarea value={query} onChange={(e) => setQuery(e.target.value)} />
            {error ? (
              <div className="error" style={{ marginTop: 12 }}>
                {error}
              </div>
            ) : null}
            <div style={{ display: "flex", gap: 10, marginTop: 14 }}>
              <button className="btn primary" type="submit" disabled={loading}>
                {loading ? "Thinking..." : "Ask"}
              </button>
              <button className="btn" type="button" disabled={loading} onClick={() => setQuery("")}>
                Clear
              </button>
            </div>
          </form>
        </div>

        <div className="card">
          <h2>Answer</h2>
          <p className="muted">If OpenAI is configured, the service may generate answers using retrieved context.</p>

          {result ? (
            <>
              <div className="subtle" style={{ marginTop: 14 }}>
                <div style={{ display: "flex", justifyContent: "space-between", gap: 10, flexWrap: "wrap" }}>
                  <div style={{ fontWeight: 900 }}>Answer</div>
                  <div className="muted">LLM used: {result.llm_used ? "Yes" : "No"}</div>
                </div>
                <div style={{ marginTop: 10 }}>{result.answer}</div>
              </div>

              <div className="subtle" style={{ marginTop: 14 }}>
                <div style={{ fontWeight: 900, marginBottom: 8 }}>Sources</div>
                {result.sources.length ? (
                  <div className="grid">
                    {result.sources.map((s) => (
                      <details key={`${s.id ?? "src"}:${s.score}`} className="subtle">
                        <summary style={{ cursor: "pointer", fontWeight: 800 }}>
                          {(s.type || "doc").toUpperCase()} {s.city ? `• ${s.city}` : ""}{" "}
                          {s.locality ? `• ${s.locality}` : ""}{" "}
                          <span className="muted" style={{ fontWeight: 700 }}>
                            (score {s.score.toFixed(3)})
                          </span>
                        </summary>
                        <pre className="pre" style={{ marginTop: 10 }}>
                          {s.text}
                        </pre>
                      </details>
                    ))}
                  </div>
                ) : (
                  <div className="muted">No sources returned.</div>
                )}
              </div>
            </>
          ) : (
            <div className="subtle" style={{ marginTop: 14 }}>
              <div className="muted">Submit a query to see the answer and sources.</div>
            </div>
          )}
        </div>
      </section>
    </>
  );
}

