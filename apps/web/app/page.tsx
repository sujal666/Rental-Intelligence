import Image from "next/image";
import Link from "next/link";

import styles from "./landing.module.css";

export default function HomePage() {
  return (
    <>
      <section className={styles.hero}>
        <div className={styles.heroBg} aria-hidden="true">
          <Image src="/mumbai2.jpg" alt="" fill priority sizes="100vw" className={styles.heroBgImage} />
          <div className={styles.heroBgOverlay} />
        </div>
        <div className={styles.heroInner}>
          <div className={styles.heroCopy}>
            <div className={styles.kicker}>AI Rental Intelligence</div>
            <h1 className={styles.title}>Discover a fair rent for any home in seconds.</h1>
            <p className={styles.subtitle}>
              Predict fair monthly rent, detect overpriced/underpriced listings, explore market snapshots, and ask
              grounded questions over the dataset insights.
            </p>
            <div className={styles.ctas}>
              <Link className={styles.ctaSecondary} href="/predict">
                Get started
              </Link>
              {/* <Link className={styles.ctaSecondary} href="/insights">
                Explore insights
              </Link> */}
            </div>
          </div>
        </div>
        <div className={styles.fog} aria-hidden="true" />
      </section>

      <section className={styles.afterHero}>
        <div className={styles.afterInner}>
          <div className={styles.leadGrid}>
            <div>
              <div className={styles.micro}>Built for real listings</div>
              <p className={styles.p} style={{ marginTop: 10 }}>
                Use the predictor for a confidence range, then validate a listing with pricing status and market
                context.
              </p>
            </div>
            <div>
              <h2 className={styles.h2}>Rental intelligence for Mumbai and beyond.</h2>
              <p className={styles.p}>
                This platform combines regression modeling, pricing classification, precomputed market insights, and a
                retrieval-based chat experience to make rental decisions faster and more explainable.
              </p>
            </div>
          </div>

          <div className={styles.featureGrid}>
            <div className={styles.featureCard}>
              <div className={styles.icon} aria-hidden="true">
                P
              </div>
              <h3 className={styles.featureTitle}>Fair rent prediction</h3>
              <p className={styles.featureText}>
                Enter city, locality, area, BHK and furnishing to get a predicted rent + uncertainty range.
              </p>
            </div>
            <div className={styles.featureCard}>
              <div className={styles.icon} aria-hidden="true" style={{ background: "linear-gradient(135deg,#22c55e,#16a34a)" }}>
                S
              </div>
              <h3 className={styles.featureTitle}>Pricing status</h3>
              <p className={styles.featureText}>
                Compare the listing price with predicted rent to label it Underpriced, Fair, or Overpriced.
              </p>
            </div>
            <div className={styles.featureCard}>
              <div className={styles.icon} aria-hidden="true" style={{ background: "linear-gradient(135deg,#f59e0b,#ef4444)" }}>
                R
              </div>
              <h3 className={styles.featureTitle}>Insights + RAG chat</h3>
              <p className={styles.featureText}>
                Browse city/locality snapshots and ask questions grounded in retrieved insight documents.
              </p>
            </div>
          </div>

          <div className={styles.ctaRow}>
            <div className={styles.ctaRowLeft}>
              <h3 className={styles.ctaRowTitle}>Try it with a real listing</h3>
              <p className={styles.ctaRowText}>Start with prediction, then check pricing status for your rent.</p>
            </div>
            <div className={styles.ctaRowRight}>
              <Link className={styles.ctaDark} href="/predict">
                Predict rent
              </Link>
              <Link className={styles.ctaLight} href="/pricing">
                Pricing status
              </Link>
            </div>
          </div>
        </div>
      </section>
    </>
  );
}
