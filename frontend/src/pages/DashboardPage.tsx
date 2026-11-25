import { Link } from 'react-router-dom'
import { HealthStatus } from '../components/HealthStatus'

export function DashboardPage() {
  return (
    <div className="mx-auto max-w-3xl space-y-8">
      <header className="space-y-3">
        <p className="m-0 text-sm tracking-wide text-[var(--muted)] uppercase">
          Research overview
        </p>
        <h1 className="m-0 text-3xl font-normal tracking-tight">
          Language &amp; Meaning Lab
        </h1>
        <p className="m-0 text-lg leading-relaxed text-[var(--muted)]">
          To what extent can language models acquire, represent, and use
          linguistic meaning through statistical and inferential relationships,
          and what role does the external world play in establishing reference?
        </p>
      </header>

      <section className="space-y-3" aria-labelledby="dash-status">
        <h2 id="dash-status" className="m-0 text-xl font-normal">
          System status
        </h2>
        <HealthStatus />
      </section>

      <section className="space-y-3" aria-labelledby="dash-activity">
        <h2 id="dash-activity" className="m-0 text-xl font-normal">
          Research activity
        </h2>
        <div
          className="rounded-md border border-dashed border-[var(--border)] bg-[var(--card)] px-4 py-6 text-sm text-[var(--muted)]"
          role="status"
        >
          No saved experiments, notebook entries, or evidence yet. Activity here
          will reflect persisted data only—never simulated progress.
        </div>
        <p className="m-0 text-sm text-[var(--muted)]">
          Start with{' '}
          <Link className="text-[var(--accent)]" to="/weeks/1">
            Week 1 — Meaning and Representation
          </Link>
          .
        </p>
      </section>
    </div>
  )
}
