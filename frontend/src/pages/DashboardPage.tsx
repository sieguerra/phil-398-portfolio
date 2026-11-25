import { Link } from 'react-router-dom'
import { ArrowRight, Beaker, Database, Globe2 } from 'lucide-react'
import { HealthStatus } from '../components/HealthStatus'
import { StatusBadge } from '../components/StatusBadge'
import { WEEK1_EXPERIMENT } from '../data/week1Readings'
import { WEEK_TOPICS } from '../lib/nav'
import { defaultWeekStatus } from '../lib/researchStatus'

export function DashboardPage() {
  const week1Status = defaultWeekStatus(1)

  return (
    <div className="mx-auto max-w-5xl space-y-8">
      <header className="space-y-3">
        <p className="m-0 text-sm tracking-wide text-[var(--muted)] uppercase">
          Research overview
        </p>
        <h1 className="m-0 text-3xl font-normal tracking-tight sm:text-4xl">
          Language &amp; Meaning Lab
        </h1>
        <p className="m-0 max-w-3xl text-lg leading-relaxed text-[var(--muted)]">
          To what extent can language models acquire, represent, and use
          linguistic meaning through statistical and inferential relationships,
          and what role does the external world play in establishing reference?
        </p>
      </header>

      <section className="grid gap-4 lg:grid-cols-[1.4fr_1fr]">
        <div className="rounded-lg border border-[var(--border)] bg-[var(--card)] p-5">
          <div className="mb-3 flex flex-wrap items-center gap-2">
            <Beaker className="h-4 w-4 text-[var(--accent)]" aria-hidden />
            <h2 className="m-0 text-lg font-medium">Current focus · Week 1</h2>
            <StatusBadge status={week1Status} />
          </div>
          <p className="mt-0 mb-2 text-sm font-medium text-[var(--fg)]">
            {WEEK1_EXPERIMENT.title}
          </p>
          <p className="m-0 text-sm leading-relaxed text-[var(--muted)]">
            {WEEK1_EXPERIMENT.researchQuestion}
          </p>
          <Link
            to="/weeks/1/overview"
            className="mt-4 inline-flex items-center gap-1 text-sm text-[var(--accent)] no-underline"
          >
            Open Week 1 workspace <ArrowRight className="h-4 w-4" />
          </Link>
        </div>
        <div className="space-y-3">
          <h2 className="m-0 text-lg font-medium">System status</h2>
          <HealthStatus />
        </div>
      </section>

      <section aria-labelledby="weeks-heading" className="space-y-3">
        <h2 id="weeks-heading" className="m-0 text-xl font-normal">
          Seven-week timeline
        </h2>
        <div className="grid gap-2 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
          {[1, 2, 3, 4, 5, 6, 7].map((week) => {
            const status = defaultWeekStatus(week)
            return (
              <Link
                key={week}
                to={`/weeks/${week}/overview`}
                className="rounded-lg border border-[var(--border)] bg-[var(--card)] p-3 no-underline transition-colors hover:border-[var(--accent)]"
              >
                <div className="mb-2 flex items-center justify-between gap-2">
                  <span className="text-sm font-medium text-[var(--fg)]">
                    Week {week}
                  </span>
                  <StatusBadge status={status} />
                </div>
                <p className="m-0 text-xs leading-snug text-[var(--muted)]">
                  {WEEK_TOPICS[week]}
                </p>
              </Link>
            )
          })}
        </div>
      </section>

      <section className="grid gap-4 md:grid-cols-3">
        <Link
          to="/datasets"
          className="rounded-lg border border-[var(--border)] bg-[var(--card)] p-4 no-underline hover:border-[var(--accent)]"
        >
          <Database className="mb-2 h-4 w-4 text-[var(--accent)]" />
          <p className="m-0 font-medium text-[var(--fg)]">Dataset Library</p>
          <p className="mt-1 mb-0 text-sm text-[var(--muted)]">
            Inspect and edit the 48-sentence Week 1 main set.
          </p>
        </Link>
        <Link
          to="/twin-earth"
          className="rounded-lg border border-[var(--border)] bg-[var(--card)] p-4 no-underline hover:border-[var(--accent)]"
        >
          <Globe2 className="mb-2 h-4 w-4 text-[var(--accent)]" />
          <p className="m-0 font-medium text-[var(--fg)]">Twin Earth</p>
          <p className="mt-1 mb-0 text-sm text-[var(--muted)]">
            Independent project shell — not yet implemented as an experiment.
          </p>
        </Link>
        <div className="rounded-lg border border-dashed border-[var(--border)] bg-[var(--card)] p-4">
          <p className="m-0 font-medium text-[var(--fg)]">Research activity</p>
          <p className="mt-1 mb-0 text-sm text-[var(--muted)]">
            No completed runs or portfolio evidence yet. This panel stays empty
            until you save real work.
          </p>
        </div>
      </section>
    </div>
  )
}
