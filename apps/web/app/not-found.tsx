import Link from "next/link";

export default function NotFound() {
  return (
    <div className="card" style={{ marginTop: 18 }}>
      <h2>Page not found</h2>
      <p className="muted">That route doesn’t exist.</p>
      <div style={{ marginTop: 12 }}>
        <Link className="btn primary" href="/">
          Go home
        </Link>
      </div>
    </div>
  );
}

