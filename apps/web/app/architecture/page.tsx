import Link from 'next/link';

import { ArchitectureCanvas } from '../../components/architecture-canvas';


export default function ArchitecturePage() {
  return (
    <main className="page-shell architecture-page-shell">
      <section className="section-tight architecture-page-intro">
        <div className="card page-intro stack">
          <span className="eyebrow">Architecture View</span>
          <h1>Architecture Canvas</h1>
          <p className="muted">
            Dedicated full-screen view for the system canvas so it stays visible, easier to inspect, and easier to navigate.
          </p>
          <div className="topbar-actions">
            <Link className="button hero-link" href="/">
              Back to Dashboard
            </Link>
            <a className="button secondary hero-link" href="#architecture-canvas">
              Jump to Canvas
            </a>
          </div>
        </div>
      </section>

      <ArchitectureCanvas fullScreen />
    </main>
  );
}
