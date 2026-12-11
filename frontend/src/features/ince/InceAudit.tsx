import { useQuery } from '@tanstack/react-query'
import { fetchAudit } from '../../services/inceApi'

export function InceAudit() {
  const audit = useQuery({ queryKey: ['ince-audit'], queryFn: () => fetchAudit(false) })
  const data = audit.data

  if (audit.isLoading) return <p className="text-[var(--muted)]">Running methodological audit…</p>
  if (!data) return <p className="text-[var(--danger)]">Audit unavailable.</p>

  const counts = (data.counts || {}) as Record<string, unknown>
  const core = (data.core_real_runs_verified || {}) as {
    conversations?: number
    responses?: number
    experiments?: Record<string, unknown>[]
  }

  return (
    <div className="space-y-6 text-sm">
      <p className="m-0 text-[var(--muted)]">{String(data.disclaimer)}</p>

      <section className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
        <Stat label="Core conversations" value={core.conversations} />
        <Stat label="Core responses" value={core.responses} />
        <Stat label="Completed (scoped)" value={counts.completed_trials} />
        <Stat label="Failed (scoped)" value={counts.failed_trials} />
      </section>

      <section className="space-y-2">
        <h2 className="m-0 font-serif text-2xl">Core real runs</h2>
        {(core.experiments || []).map((exp) => (
          <article key={String(exp.experiment_id)} className="rounded-xl border border-[var(--border)] p-3">
            <code>{String(exp.experiment_id)}</code>
            <p className="m-0 text-[var(--muted)]">
              present={String(exp.present)} · completed={String(exp.completed_trials)} · responses=
              {String(exp.responses)}
            </p>
            {exp.notes ? <p className="mb-0 mt-1">{String(exp.notes)}</p> : null}
          </article>
        ))}
      </section>

      <section className="space-y-2">
        <h2 className="m-0 font-serif text-2xl">Qwen → DeepSeek replacements</h2>
        <pre className="overflow-auto rounded-xl bg-[var(--sidebar)] p-3 text-xs">
          {JSON.stringify(data.known_replacements, null, 2)}
        </pre>
        <p className="m-0 text-[var(--muted)]">
          Replacement responses must not be attributed to Qwen. Original hang/failure records are
          preserved in trial error logs where applicable.
        </p>
      </section>

      <section className="space-y-2">
        <h2 className="m-0 font-serif text-2xl">History preservation issues</h2>
        {Array.isArray(data.history_preservation_issues) &&
        (data.history_preservation_issues as unknown[]).length === 0 ? (
          <p className="m-0 text-[var(--muted)]">No history issues detected in scoped corpus.</p>
        ) : (
          <pre className="overflow-auto rounded-xl bg-[var(--sidebar)] p-3 text-xs">
            {JSON.stringify(data.history_preservation_issues, null, 2)}
          </pre>
        )}
      </section>

      <section className="space-y-2">
        <h2 className="m-0 font-serif text-2xl">Scoring flags</h2>
        <pre className="overflow-auto rounded-xl bg-[var(--sidebar)] p-3 text-xs">
          {JSON.stringify(data.scoring_flags, null, 2)}
        </pre>
        <p className="m-0 text-[var(--muted)]">
          Flags often mark preliminary AI totals with confirmed_by_researcher=false — expected until
          you manually confirm.
        </p>
      </section>

      <section className="space-y-2">
        <h2 className="m-0 font-serif text-2xl">Configuration differences</h2>
        <pre className="max-h-96 overflow-auto rounded-xl bg-[var(--sidebar)] p-3 text-xs">
          {JSON.stringify(data.configuration_differences, null, 2)}
        </pre>
      </section>
    </div>
  )
}

function Stat({ label, value }: { label: string; value: unknown }) {
  return (
    <div className="rounded-xl border border-[var(--border)] p-3">
      <p className="m-0 text-2xl font-semibold tabular-nums">{value == null ? '—' : String(value)}</p>
      <p className="m-0 text-xs text-[var(--muted)]">{label}</p>
    </div>
  )
}
