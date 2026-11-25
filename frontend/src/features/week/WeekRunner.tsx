import { useOutletContext } from 'react-router-dom'
import { Panel, btnGhost, btnPrimary } from '../../components/ui/Panel'
import type { ExperimentStatus } from '../../lib/researchStatus'

type Ctx = { week: number; status: ExperimentStatus }

export function WeekRunner() {
  const { week, status } = useOutletContext<Ctx>()

  if (week !== 1) {
    return (
      <Panel title="Experiment runner">
        <p className="m-0 text-sm text-[var(--muted)]">
          No executable experiment module for this week.
        </p>
      </Panel>
    )
  }

  return (
    <div className="space-y-4">
      <Panel title="Model preparation">
        <div className="grid gap-3 sm:grid-cols-2">
          <div className="rounded-md border border-[var(--border)] p-3">
            <p className="m-0 font-medium">Word2Vec (Gensim / text8)</p>
            <p className="mt-1 mb-3 text-sm text-[var(--muted)]">
              Static baseline. Not prepared — downloads/training require the model
              prep service (issue #7).
            </p>
            <button type="button" className={btnGhost} disabled title="Issue #7">
              Prepare Word2Vec
            </button>
          </div>
          <div className="rounded-md border border-[var(--border)] p-3">
            <p className="m-0 font-medium">BERT base uncased</p>
            <p className="mt-1 mb-3 text-sm text-[var(--muted)]">
              Contextual model, primary layer 8. Explicit prepare only — never on
              app boot.
            </p>
            <button type="button" className={btnGhost} disabled title="Issue #7">
              Prepare BERT
            </button>
          </div>
        </div>
      </Panel>

      <Panel title="Run Experiment 01">
        <p className="mt-0 mb-3 text-sm text-[var(--muted)]">
          Current status: <strong>{status}</strong>. Execution requires a frozen
          design and prepared models. The runner will compute real similarities —
          never fabricated scores.
        </p>
        <div className="flex flex-wrap gap-2">
          <button
            type="button"
            className={btnPrimary}
            disabled
            title="Requires issues #6–#8"
          >
            Start experiment
          </button>
          <button type="button" className={btnGhost} disabled title="No active job">
            Cancel run
          </button>
        </div>
        <div
          className="mt-4 rounded-md border border-dashed border-[var(--border)] px-3 py-6 text-sm text-[var(--muted)]"
          role="status"
        >
          No run in progress. Progress and history appear here after the job
          API lands.
        </div>
      </Panel>
    </div>
  )
}
