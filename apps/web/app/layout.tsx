import type { Metadata } from "next";
import Link from "next/link";

import "./globals.css";

export const metadata: Metadata = {
  title: "Rental Intelligence",
  description: "AI Rental Intelligence Platform (Prediction, Pricing, Insights, RAG Chat)",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <div className="topbar">
          <div className="topbar-inner">
            <Link className="brand" href="/">
              <span className="brand-mark" aria-hidden="true" />
              <span>Rental Intelligence</span>
            </Link>
            <nav className="nav" aria-label="Primary">
              <Link href="/">Home</Link>
              <Link href="/predict">Predict</Link>
              <Link href="/pricing">Pricing</Link>
              <Link href="/insights">Insights</Link>
              <Link href="/chat">Chat</Link>
              <Link className="nav-cta" href="/predict">
                Get started
              </Link>
            </nav>
          </div>
        </div>
        <main className="container">{children}</main>
        {/* <footer className="container footer">
          Built on the Indian rental dataset. Predictions are indicative; verify with locality, amenities, and recency.
        </footer> */}
      </body>
    </html>
  );
}
