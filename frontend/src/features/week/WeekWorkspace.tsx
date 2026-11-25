import { NavLink, Outlet, useParams } from 'react-router-dom'
import { StatusBadge } from '../../components/StatusBadge'
import { WEEK_TOPICS } from '../../lib/nav'
import {
  defaultWeekStatus,
  type ExperimentStatus,
} from '../../lib/researchStatus'
import { useEffect, useState } from 'react'

const SECTIONS = [
  { slug: 'overview', label: 'Overview' },
  { slug: 'notes', label: 'Philosophical Notes' },
  { slug: 'design', label: 'Experimental Design' },
  { slug: 'runner', label: 'Experiment Runner' },
  { slug: 'results', label: 'Results Explorer' },
  { slug: 'analysis', label: 'Philosophical Analysis' },
] as const

export function WeekWorkspace() {
  const { weekId } = useParams()
  const week = Number(weekId)
  const topic = WEEK_TOPICS[week]
  const [status, setStatus] = useState<ExperimentStatus>('not_started')

  useEffect(() => {
    setStatus(defaultWeekStatus(week))
    const onStorage = () => setStatus(defaultWeekStatus(week))
    window.addEventListener('storage', onStorage)
    window.addEventListener('lml-status', onStorage)
    return () => {
      window.removeEventListener('storage', onStorage)
      window.removeEventListener('lml-status', onStorage)
    }
  }, [week])

  if (!topic) {
    return (
      <p className="text-[var(--muted)]">Unknown week. Choose weeks 1–7.</p>
    )
  }

  return (
    <div className="mx-auto max-w-5xl space-y-6">
      <header className="flex flex-wrap items-start justify-between gap-4">
        <div className="space-y-2">
          <p className="m-0 text-sm text-[var(--muted)]">Weekly research workspace</p>
          <h1 className="m-0 text-3xl font-normal tracking-tight">
            Week {week} — {topic}
          </h1>
          {week !== 1 && (
            <p className="m-0 max-w-2xl text-sm text-[var(--muted)]">
              Experiment module not implemented for this week. Notes structure is
              available; runner and results stay empty by design.
            </p>
          )}
        </div>
        <StatusBadge status={status} />
      </header>

      <nav
        aria-label="Week sections"
        className="flex gap-1 overflow-x-auto border-b border-[var(--border)] pb-px"
      >
        {SECTIONS.map((section) => (
          <NavLink
            key={section.slug}
            to={`/weeks/${week}/${section.slug}`}
            className={({ isActive }) =>
              `shrink-0 border-b-2 px-3 py-2 text-sm no-underline transition-colors ${
                isActive
                  ? 'border-[var(--accent)] text-[var(--accent)]'
                  : 'border-transparent text-[var(--muted)] hover:text-[var(--fg)]'
              }`
            }
          >
            {section.label}
          </NavLink>
        ))}
      </nav>

      <Outlet context={{ week, topic, status }} />
    </div>
  )
}
