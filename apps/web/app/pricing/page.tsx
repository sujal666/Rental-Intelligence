"use client";

import { useState } from "react";

import { Field } from "../../components/Field";
import { StatusBadge } from "../../components/StatusBadge";
import { pricingStatus } from "../../lib/api";
import { formatInr, formatPercent } from "../../lib/format";
import { CITY_OPTIONS, FURNISHING_OPTIONS, defaultListingForm, toListingRequest } from "../../lib/listing";

export default function PricingPage() {
  const [form, setForm] = useState(defaultListingForm());
  const [actualRent, setActualRent] = useState("55000");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<{
    predicted: number;
    actual: number;
    status: "Underpriced" | "Fair" | "Overpriced";
    deviation: number;
  } | null>(null);

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setResult(null);

    let payload;
    try {
      const listing = toListingRequest(form);
      const actual = Number(actualRent);
      if (!Number.isFinite(actual) || actual <= 0) throw new Error("Actual rent must be a positive number");
      payload = { ...listing, actual_rent: actual };
    } catch (err) {
      setError(err instanceof Error ? err.message : "Invalid input");
      return;
    }

    setLoading(true);
    try {
      const r = await pricingStatus(payload);
      setResult({
        predicted: r.predicted_rent,
        actual: r.actual_rent,
        status: r.status,
        deviation: r.deviation_percent,
      });
    } catch (err) {
      setError(err instanceof Error ? err.message : "Request failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <>
      <section className="hero">
        <h1>Pricing status</h1>
        <p>Compare actual rent to predicted rent to classify the listing’s pricing.</p>
      </section>

      <section className="split" style={{ marginTop: 16 }}>
        <div className="card">
          <h2>Listing details</h2>
          <p className="muted">Same inputs as prediction, plus the rent you saw on the listing.</p>

          <form onSubmit={onSubmit} style={{ marginTop: 14 }}>
            <div className="row cols-2">
              <Field label="City">
                <select value={form.city} onChange={(e) => setForm((s) => ({ ...s, city: e.target.value }))}>
                  {CITY_OPTIONS.map((c) => (
                    <option key={c} value={c}>
                      {c}
                    </option>
                  ))}
                </select>
              </Field>

              <Field label="Locality">
                <input value={form.locality} onChange={(e) => setForm((s) => ({ ...s, locality: e.target.value }))} />
              </Field>
            </div>

            <div className="row cols-2" style={{ marginTop: 12 }}>
              <Field label="Furnishing">
                <select
                  value={form.furnishing}
                  onChange={(e) => setForm((s) => ({ ...s, furnishing: e.target.value }))}
                >
                  {FURNISHING_OPTIONS.map((f) => (
                    <option key={f} value={f}>
                      {f}
                    </option>
                  ))}
                </select>
              </Field>

              <Field label="House type">
                <input
                  value={form.house_type}
                  onChange={(e) => setForm((s) => ({ ...s, house_type: e.target.value }))}
                />
              </Field>
            </div>

            <div className="row cols-3" style={{ marginTop: 12 }}>
              <Field label="Area (sqft)">
                <input value={form.area} onChange={(e) => setForm((s) => ({ ...s, area: e.target.value }))} />
              </Field>
              <Field label="Beds (BHK)">
                <input value={form.beds} onChange={(e) => setForm((s) => ({ ...s, beds: e.target.value }))} />
              </Field>
              <Field label="Bathrooms">
                <input
                  value={form.bathrooms}
                  onChange={(e) => setForm((s) => ({ ...s, bathrooms: e.target.value }))}
                />
              </Field>
            </div>

            <div className="row cols-3" style={{ marginTop: 12 }}>
              <Field label="Balconies">
                <input
                  value={form.balconies}
                  onChange={(e) => setForm((s) => ({ ...s, balconies: e.target.value }))}
                />
              </Field>
              <Field label="Area rate (optional)">
                <input
                  value={form.area_rate}
                  onChange={(e) => setForm((s) => ({ ...s, area_rate: e.target.value }))}
                  placeholder="e.g., 90"
                />
              </Field>
              <Field label="Actual rent (INR)">
                <input value={actualRent} onChange={(e) => setActualRent(e.target.value)} />
              </Field>
            </div>

            {error ? (
              <div className="error" style={{ marginTop: 12 }}>
                {error}
              </div>
            ) : null}

            <div style={{ display: "flex", gap: 10, marginTop: 14 }}>
              <button className="btn primary" type="submit" disabled={loading}>
                {loading ? "Checking..." : "Check status"}
              </button>
              <button
                className="btn"
                type="button"
                onClick={() => {
                  setForm(defaultListingForm());
                  setActualRent("55000");
                  setResult(null);
                  setError(null);
                }}
                disabled={loading}
              >
                Reset
              </button>
            </div>
          </form>
        </div>

        <div className="card">
          <h2>Result</h2>
          <p className="muted">Classification uses +/-15% thresholds vs predicted rent.</p>

          {result ? (
            <div className="subtle" style={{ marginTop: 14 }}>
              <div style={{ display: "flex", gap: 10, alignItems: "center", flexWrap: "wrap" }}>
                <StatusBadge status={result.status} />
                <span className="muted">Deviation: {formatPercent(result.deviation)}</span>
              </div>
              <div style={{ marginTop: 12 }} className="row cols-2">
                <div className="subtle">
                  <div className="muted">Predicted</div>
                  <div style={{ fontSize: 22, fontWeight: 900 }}>{formatInr(result.predicted)}</div>
                </div>
                <div className="subtle">
                  <div className="muted">Actual</div>
                  <div style={{ fontSize: 22, fontWeight: 900 }}>{formatInr(result.actual)}</div>
                </div>
              </div>
            </div>
          ) : (
            <div className="subtle" style={{ marginTop: 14 }}>
              <div className="muted">Submit the form to classify pricing.</div>
            </div>
          )}
        </div>
      </section>
    </>
  );
}

