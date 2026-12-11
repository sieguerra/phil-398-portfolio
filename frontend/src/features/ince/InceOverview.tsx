import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { fetchInceOverview, fetchScenarios } from '../../services/inceApi'

export function InceOverview() {
  const overview = useQuery({ queryKey: ['ince-overview'], queryFn: fetchInceOverview })
  const scenarios = useQuery({ queryKey: ['ince-scenarios'], queryFn: fetchScenarios })

  if (overview.isLoading) return <p className="text-[var(--muted)]">Loading overview…</p>
  if (overview.isError || !overview.data) {
    return <p className="text-[var(--danger)]">Could not load INCE overview. Is the API running?</p>
  }

  const data = overview.data

  return (
    <div className="space-y-8">
      <section className="space-y-3">
        <h2 className="m-0 font-serif text-2xl">Research question</h2>
        <p className="m-0 text-lg leading-relaxed">{data.research_question}</p>
        <p className="m-0 text-sm text-[var(--muted)]">{data.neutrality_note}</p>
      </section>

      <section className="grid gap-6 md:grid-cols-2">
        <div className="space-y-3">
          <h3 className="m-0 text-lg font-semibold">Theoretical motivation</h3>
          <p className="m-0 text-sm leading-relaxed text-[var(--muted)]">
            Conceptual understanding, on Brandom&apos;s inferentialism, involves practical mastery
            of inferential relations within normative discursive practices — not merely producing
            correct linguistic responses. This experiment operationalizes observable aspects of
            those capacities without claiming that performance establishes genuine normative status.
          </p>
        </div>
        <div className="space-y-3">
          <h3 className="m-0 text-lg font-semibold">Analytical distinctions</h3>
          <ol className="m-0 list-decimal space-y-1 pl-5 text-sm text-[var(--muted)]">
            {data.distinctions.map((item) => (
              <li key={item}>{item}</li>
            ))}
          </ol>
          <p className="m-0 text-xs text-[var(--muted)]">
            Proposed for this project; not an official Brandom four-level taxonomy.
          </p>
        </div>
      </section>

      <section className="space-y-3">
        <h3 className="m-0 text-lg font-semibold">Experimental structure</h3>
        <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 md:grid-cols-6">
          {Object.entries(data.default_configuration).map(([key, value]) => (
            <div key={key} className="rounded-xl border border-[var(--border)] bg-[var(--card)] p-3">
              <p className="m-0 text-2xl font-semibold tabular-nums">{value}</p>
              <p className="m-0 text-xs text-[var(--muted)]">{key.replaceAll('_', ' ')}</p>
            </div>
          ))}
        </div>
      </section>

      <section className="space-y-3">
        <h3 className="m-0 text-lg font-semibold">Conditions</h3>
        <div className="grid gap-4 md:grid-cols-2">
          {(scenarios.data || []).map((s) => (
            <article
              key={s.id}
              className="rounded-xl border border-[var(--border)] bg-[var(--card)] p-4"
            >
              <p className="m-0 text-xs uppercase tracking-wide text-[var(--muted)]">{s.condition}</p>
              <h4 className="mt-1 mb-2 font-serif text-xl">{s.label}</h4>
              <p className="m-0 text-sm text-[var(--muted)]">{s.description}</p>
            </article>
          ))}
        </div>
      </section>

      <section className="space-y-2">
        <h3 className="m-0 text-lg font-semibold">Current status</h3>
        <p className="m-0 text-sm text-[var(--muted)]">
          Stored experiments: {data.status.experiment_count}
          {data.status.latest
            ? ` · Latest: ${(data.status.latest as { experiment_id?: string }).experiment_id}`
            : ' · No runs yet'}
        </p>
        <Link to="../runner" className="text-sm text-[var(--accent)]">
          Open experiment runner →
        </Link>
      </section>

      <section className="space-y-2">
        <h3 className="m-0 text-lg font-semibold">Methodological limitations</h3>
        <ul className="m-0 list-disc space-y-1 pl-5 text-sm text-[var(--muted)]">
          {data.methodological_limitations.map((item) => (
            <li key={item}>{item}</li>
          ))}
        </ul>
      </section>
    </div>
  )
}
