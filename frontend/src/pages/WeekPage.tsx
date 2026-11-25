import { Link, useParams } from 'react-router-dom'
import { PagePlaceholder } from '../components/PagePlaceholder'
import { WEEK_TOPICS } from '../lib/nav'

const SECTIONS = [
  { slug: 'overview', label: 'Overview' },
  { slug: 'notes', label: 'Philosophical Notes' },
  { slug: 'design', label: 'Experimental Design' },
  { slug: 'runner', label: 'Experiment Runner' },
  { slug: 'results', label: 'Results Explorer' },
  { slug: 'analysis', label: 'Philosophical Analysis' },
] as const

export function WeekPage() {
  const { weekId } = useParams()
  const week = Number(weekId)
  const topic = WEEK_TOPICS[week]

  if (!topic) {
    return (
      <PagePlaceholder
        title="Unknown week"
        description="Weekly workspaces are numbered 1–7."
        statusNote="Choose a week from the sidebar."
      />
    )
  }

  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <header className="space-y-2">
        <p className="m-0 text-sm text-[var(--muted)]">Weekly experiment</p>
        <h1 className="m-0 text-3xl font-normal tracking-tight">
          Week {week} — {topic}
        </h1>
        <p className="m-0 text-[var(--muted)] leading-relaxed">
          Shared research workspace structure. Experiment implementation status
          will come from the database—this shell does not invent completion.
        </p>
      </header>

      <nav aria-label="Week sections">
        <ul className="m-0 flex list-none flex-wrap gap-2 p-0">
          {SECTIONS.map((section) => (
            <li key={section.slug}>
              <Link
                to={`/weeks/${week}/${section.slug}`}
                className="inline-flex rounded-md border border-[var(--border)] bg-[var(--card)] px-3 py-1.5 text-sm text-[var(--fg)] no-underline hover:border-[var(--accent)]"
              >
                {section.label}
              </Link>
            </li>
          ))}
        </ul>
      </nav>

      <div
        className="rounded-md border border-dashed border-[var(--border)] bg-[var(--card)] px-4 py-8 text-sm text-[var(--muted)]"
        role="status"
      >
        {week === 1
          ? 'Week 1 Experiment 01 will be wired in later issues. No results are shown here yet.'
          : `Week ${week} is a research workspace shell. The experiment module is not implemented.`}
      </div>
    </div>
  )
}

export function WeekSectionPage() {
  const { weekId, section } = useParams()
  const week = Number(weekId)
  const topic = WEEK_TOPICS[week]
  const meta = SECTIONS.find((s) => s.slug === section)

  if (!topic || !meta) {
    return (
      <PagePlaceholder
        title="Section not found"
        description="Use the week navigation to open a valid section."
      />
    )
  }

  return (
    <PagePlaceholder
      title={`Week ${week} · ${meta.label}`}
      description={`${topic}. Placeholder section — content arrives with later research features.`}
      statusNote="Empty on purpose: no fabricated notes, metrics, or run history."
    />
  )
}
