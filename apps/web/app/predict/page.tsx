"use client";

import { useMemo, useState } from "react";

import { Field } from "../../components/Field";
import { predict } from "../../lib/api";
import { formatInr } from "../../lib/format";
import { CITY_OPTIONS, FURNISHING_OPTIONS, defaultListingForm, toListingRequest } from "../../lib/listing";

export default function PredictPage() {
  const [form, setForm] = useState(defaultListingForm());
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<{ predicted: number; low: number; high: number } | null>(null);

  const payloadPreview = useMemo(() => {
    try {
      return toListingRequest(form);
    } catch {
      return null;
    }
  }, [form]);

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setResult(null);

    let payload;
    try {
      payload = toListingRequest(form);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Invalid input");
      return;
    }

    setLoading(true);
    try {
      const r = await predict(payload);
      setResult({ predicted: r.predicted_rent, low: r.lower_rent, high: r.upper_rent });
    } catch (err) {
      setError(err instanceof Error ? err.message : "Request failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <>
      <section className="hero">
        <h1>Predict fair rent</h1>
        <p>Estimate a fair monthly rent and an uncertainty range for a listing.</p>
      </section>

      <section className="split" style={{ marginTop: 16 }}>
        <div className="card">
          <h2>Listing details</h2>
          <p className="muted">Fill details close to the listing you’re evaluating.</p>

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

              <Field label="Locality" hint="Example: Powai, Goregaon East, Mundhwa">
                <input
                  value={form.locality}
                  onChange={(e) => setForm((s) => ({ ...s, locality: e.target.value }))}
                  placeholder="Powai"
                />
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

              <Field label="House type" hint="Free text; used for normalization (Flat/House/Villa/etc.)">
                <input
                  value={form.house_type}
                  onChange={(e) => setForm((s) => ({ ...s, house_type: e.target.value }))}
                  placeholder="2 BHK Flat"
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

            <div className="row cols-2" style={{ marginTop: 12 }}>
              <Field label="Balconies">
                <input
                  value={form.balconies}
                  onChange={(e) => setForm((s) => ({ ...s, balconies: e.target.value }))}
                />
              </Field>
              <Field label="Area rate (optional)" hint="Only needed if your trained model requires it">
                <input
                  value={form.area_rate}
                  onChange={(e) => setForm((s) => ({ ...s, area_rate: e.target.value }))}
                  placeholder="e.g., 90"
                />
              </Field>
            </div>

            {error ? (
              <div className="error" style={{ marginTop: 12 }}>
                {error}
              </div>
            ) : null}

            <div style={{ display: "flex", gap: 10, marginTop: 14 }}>
              <button className="btn primary" type="submit" disabled={loading}>
                {loading ? "Predicting..." : "Predict"}
              </button>
              <button
                className="btn"
                type="button"
                onClick={() => {
                  setForm(defaultListingForm());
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
          <p className="muted">Predicted monthly rent and a 95% range (model uncertainty).</p>

          {result ? (
            <div className="subtle" style={{ marginTop: 14 }}>
              <div style={{ fontSize: 34, fontWeight: 900, letterSpacing: "-0.03em" }}>
                {formatInr(result.predicted)}
              </div>
              <div className="muted" style={{ marginTop: 6 }}>
                Range: {formatInr(result.low)} – {formatInr(result.high)}
              </div>
            </div>
          ) : (
            <div className="subtle" style={{ marginTop: 14 }}>
              <div className="muted">Submit the form to get a prediction.</div>
            </div>
          )}

          <div className="subtle" style={{ marginTop: 14 }}>
            <div style={{ fontWeight: 800, marginBottom: 6 }}>Payload preview</div>
            <pre className="pre">{payloadPreview ? JSON.stringify(payloadPreview, null, 2) : "—"}</pre>
          </div>
        </div>
      </section>
    </>
  );
}

