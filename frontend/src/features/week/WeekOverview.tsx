import { ExternalLink } from 'lucide-react'
import { useOutletContext } from 'react-router-dom'
import { Panel } from '../../components/ui/Panel'
import { StatusBadge } from '../../components/StatusBadge'
import {
  WEEK1_EXPERIMENT,
  WEEK1_KEY_CONCEPTS,
  WEEK1_READINGS,
} from '../../data/week1Readings'
import type { ExperimentStatus } from '../../lib/researchStatus'
import { useMemo, useState } from 'react'

type Ctx = { week: number; topic: string; status: ExperimentStatus }

const INTERP_KEY = 'lml-week1-reading-notes'

export function WeekOverview() {
  const { week, topic, status } = useOutletContext<Ctx>()
  const [notes, setNotes] = useState<Record<string, string>>(() => {
    try {
      return JSON.parse(localStorage.getItem(INTERP_KEY) ?? '{}') as Record<
        string,
        string
      >
    } catch {
      return {}
    }
  })

  const saveNote = (id: string, value: string) => {
    const next = { ...notes, [id]: value }
    setNotes(next)
    localStorage.setItem(INTERP_KEY, JSON.stringify(next))
  }

  const experimentTitle = useMemo(
    () =>
      week === 1
        ? WEEK1_EXPERIMENT.title
        : `Proposed investigation — ${topic}`,
    [week, topic],
  )

  if (week !== 1) {
    return (
      <div className="space-y-4">
        <Panel title="Overview">
          <p className="m-0 text-sm leading-relaxed text-[var(--muted)]">
            This week’s experiment is not implemented. Use Philosophical Notes to
            capture readings and questions. Status stays{' '}
            <StatusBadge status="not_started" /> until a module exists.
          </p>
        </Panel>
      </div>
    )
  }

  return (
    <div className="space-y-4">
      <Panel title="Experiment">
        <div className="space-y-3">
          <div className="flex flex-wrap items-center gap-2">
            <h3 className="m-0 text-lg font-normal">{experimentTitle}</h3>
            <StatusBadge status={status} />
          </div>
          <div>
            <p className="m-0 text-xs tracking-wide text-[var(--muted)] uppercase">
              Research question
            </p>
            <p className="mt-1 mb-0 text-[var(--fg)] leading-relaxed">
              {WEEK1_EXPERIMENT.researchQuestion}
            </p>
          </div>
          <div>
            <p className="m-0 text-xs tracking-wide text-[var(--muted)] uppercase">
              Working hypothesis
            </p>
            <p className="mt-1 mb-0 text-sm leading-relaxed text-[var(--muted)]">
              {WEEK1_EXPERIMENT.hypothesis}
            </p>
          </div>
          <p className="m-0 rounded-md bg-[var(--accent-soft)] px-3 py-2 text-sm text-[var(--fg)]">
            {WEEK1_EXPERIMENT.philosophicalNote}
          </p>
        </div>
      </Panel>

      <Panel title="Key concepts">
        <ul className="m-0 flex list-none flex-wrap gap-2 p-0">
          {WEEK1_KEY_CONCEPTS.map((c) => (
            <li
              key={c}
              className="rounded-full border border-[var(--border)] px-3 py-1 text-sm text-[var(--muted)]"
            >
              {c}
            </li>
          ))}
        </ul>
      </Panel>

      <Panel title="Assigned readings">
        <ul className="m-0 flex list-none flex-col gap-4 p-0">
          {WEEK1_READINGS.map((r) => (
            <li
              key={r.id}
              className="border-b border-[var(--border)] pb-4 last:border-0 last:pb-0"
            >
              <div className="flex flex-wrap items-baseline justify-between gap-2">
                <div>
                  <p className="m-0 font-medium">{r.title}</p>
                  <p className="m-0 text-sm text-[var(--muted)]">
                    {r.authors} · {r.detail}
                  </p>
                </div>
                {r.url ? (
                  <a
                    href={r.url}
                    target="_blank"
                    rel="noreferrer"
                    className="inline-flex items-center gap-1 text-sm text-[var(--accent)]"
                  >
                    Open source <ExternalLink className="h-3.5 w-3.5" />
                  </a>
                ) : null}
              </div>
              <p className="mt-2 mb-2 text-sm text-[var(--muted)]">{r.description}</p>
              <label className="block space-y-1">
                <span className="text-xs text-[var(--muted)]">
                  My interpretation (editable — not an author quotation)
                </span>
                <textarea
                  className="min-h-[4.5rem] w-full rounded-md border border-[var(--border)] bg-[var(--bg)] px-3 py-2 text-sm"
                  value={notes[r.id] ?? ''}
                  onChange={(e) => saveNote(r.id, e.target.value)}
                  placeholder="Paraphrase, questions, objections…"
                />
              </label>
            </li>
          ))}
        </ul>
      </Panel>
    </div>
  )
}
