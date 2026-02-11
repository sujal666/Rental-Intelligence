"use client";

import { useCallback, useEffect, useMemo, useRef, useState } from "react";

import type { InsightDoc, InsightsResponse } from "../../lib/api";
import { insights as fetchInsights } from "../../lib/api";
import { formatInr } from "../../lib/format";
import { CITY_OPTIONS } from "../../lib/listing";

function docTitle(doc: InsightDoc | null | undefined): string {
  const text = doc?.text || "";
  const first = text.split("\n")[0]?.trim();
  return first || "Insights";
}

function getNumber(stats: Record<string, unknown> | undefined, key: string): number | null {
  const v = stats?.[key];
  if (typeof v === "number" && Number.isFinite(v)) return v;
  return null;
}

export default function InsightsPage() {
  const [city, setCity] = useState<string>("");
  const [data, setData] = useState<InsightsResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [filter, setFilter] = useState("");

  const requestIdRef = useRef(0);

  const load = useCallback(async (nextCity: string) => {
    const id = ++requestIdRef.current;
    setLoading(true);
    setError(null);
    try {
      const r = await fetchInsights(nextCity || undefined);
      if (requestIdRef.current !== id) return;
      setData(r);
    } catch (err) {
      if (requestIdRef.current !== id) return;
      setError(err instanceof Error ? err.message : "Failed to load insights");
    } finally {
      if (requestIdRef.current !== id) return;
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void load("");
  }, [load]);

  const localityDocs = useMemo(() => {
    if (!data || !("localities" in data)) return [];
    const q = filter.trim().toLowerCase();
    if (!q) return data.localities;
    return data.localities.filter((d) => (d.locality || "").toLowerCase().includes(q));
  }, [data, filter]);

  return (
    <>
      <section className="hero">
        <h1>Market insights</h1>
        <p>Explore dataset-driven snapshots by city and locality.</p>
      </section>

      <section className="card" style={{ marginTop: 16 }}>
        <div className="row cols-2" style={{ alignItems: "end" }}>
          <div>
            <h2 style={{ margin: 0 }}>Browse</h2>
            <p className="muted" style={{ margin: "6px 0 0" }}>
              Choose a city to drill into localities.
            </p>
          </div>
          <div>
            <label>City</label>
            <select
              value={city}
              onChange={(e) => {
                const next = e.target.value;
                setCity(next);
                setFilter("");
                void load(next);
              }}
            >
              <option value="">All cities (overview)</option>
              {CITY_OPTIONS.map((c) => (
                <option key={c} value={c}>
                  {c}
                </option>
              ))}
            </select>
          </div>
        </div>

        {loading ? (
          <div className="subtle" style={{ marginTop: 14 }}>
            <div className="muted">Loading insights...</div>
          </div>
        ) : null}

        {error ? (
          <div className="error" style={{ marginTop: 14 }}>
            {error}
          </div>
        ) : null}
      </section>

      {data && "cities" in data ? (
        <section className="grid cols-2" style={{ marginTop: 16 }}>
          {data.overview ? (
            <div className="card" style={{ gridColumn: "1 / -1" }}>
              <h2>{docTitle(data.overview)}</h2>
              <div className="muted" style={{ marginTop: 6 }}>
                Median rent: {formatInr(getNumber(data.overview.stats as Record<string, unknown> | undefined, "median_rent") || NaN)}
              </div>
              <pre className="pre" style={{ marginTop: 12 }}>
                {data.overview.text}
              </pre>
            </div>
          ) : null}

          {data.cities.map((d, idx) => (
            <button
              key={d.id || d.city || `city-${idx}`}
              className="card"
              style={{ textAlign: "left", cursor: "pointer" }}
              onClick={() => {
                const next = d.city || "";
                setCity(next);
                setFilter("");
                void load(next);
              }}
            >
              <h2>{d.city || "City"}</h2>
              <div className="muted" style={{ marginTop: 6 }}>
                Median rent: {formatInr(getNumber(d.stats as Record<string, unknown> | undefined, "median_rent") || NaN)} • Listings:{" "}
                {getNumber(d.stats as Record<string, unknown> | undefined, "listings")?.toLocaleString("en-IN") || "—"}
              </div>
              <pre className="pre" style={{ marginTop: 12 }}>
                {d.text}
              </pre>
              <div className="hint" style={{ marginTop: 10 }}>
                Click to view localities
              </div>
            </button>
          ))}
        </section>
      ) : null}

      {data && "localities" in data ? (
        <section className="grid cols-2" style={{ marginTop: 16 }}>
          <div className="card" style={{ gridColumn: "1 / -1" }}>
            <h2>{data.city} insights</h2>
            <p className="muted" style={{ margin: "6px 0 0" }}>
              City snapshot + locality list from the dataset.
            </p>
          </div>

          {data.city_doc ? (
            <div className="card">
              <h2>{docTitle(data.city_doc)}</h2>
              <div className="muted" style={{ marginTop: 6 }}>
                Median rent: {formatInr(getNumber(data.city_doc.stats as Record<string, unknown> | undefined, "median_rent") || NaN)}
              </div>
              <pre className="pre" style={{ marginTop: 12 }}>
                {data.city_doc.text}
              </pre>
            </div>
          ) : (
            <div className="card">
              <h2>City snapshot</h2>
              <div className="muted">No city document available.</div>
            </div>
          )}

          <div className="card">
            <h2>Localities</h2>
            <div className="row cols-2" style={{ marginTop: 10, alignItems: "end" }}>
              <div>
                <label>Filter</label>
                <input value={filter} onChange={(e) => setFilter(e.target.value)} placeholder="Type locality name..." />
              </div>
              <div style={{ display: "flex", gap: 10 }}>
                <button className="btn" type="button" onClick={() => setFilter("")}>
                  Clear
                </button>
                <button
                  className="btn"
                  type="button"
                  onClick={() => {
                    setCity("");
                    setFilter("");
                    void load("");
                  }}
                >
                  Back to overview
                </button>
              </div>
            </div>

            <div style={{ marginTop: 12 }} className="grid">
              {localityDocs.map((d) => (
                <div key={d.id || `${d.city}:${d.locality}`} className="subtle">
                  <div style={{ display: "flex", justifyContent: "space-between", gap: 10, flexWrap: "wrap" }}>
                    <div style={{ fontWeight: 900 }}>{d.locality}</div>
                    <div className="muted">
                      Median rent: {formatInr(getNumber(d.stats as Record<string, unknown> | undefined, "median_rent") || NaN)}
                    </div>
                  </div>
                  <pre className="pre" style={{ marginTop: 10 }}>
                    {d.text}
                  </pre>
                </div>
              ))}

              {localityDocs.length === 0 ? <div className="muted">No localities match your filter.</div> : null}
            </div>
          </div>
        </section>
      ) : null}
    </>
  );
}
