import { useOutletContext } from 'react-router-dom'
import { Panel } from '../../components/ui/Panel'

type Ctx = { week: number }

export function WeekResults() {
  const { week } = useOutletContext<Ctx>()

  return (
    <div className="space-y-4">
      <Panel title="Results overview">
        <div
          className="rounded-md border border-dashed border-[var(--border)] px-3 py-10 text-center text-sm text-[var(--muted)]"
          role="status"
        >
          {week === 1
            ? 'Empty state — no completed run. Heatmaps, PCA, and pair inspector will render only from persisted experiment output.'
            : 'No experiment module; no results to display.'}
        </div>
      </Panel>
      {week === 1 ? (
        <div className="grid gap-4 md:grid-cols-2">
          <Panel title="Similarity heatmap">
            <p className="m-0 text-sm text-[var(--muted)]">
              Awaiting run data for bank / bat / crane.
            </p>
          </Panel>
          <Panel title="PCA projection">
            <p className="m-0 text-sm text-[var(--muted)]">
              Projection of contextual vectors — labeled as a projection, not a
              picture of meaning.
            </p>
          </Panel>
          <Panel title="Pair inspector">
            <p className="m-0 text-sm text-[var(--muted)]">
              Select two sentences after a run to inspect tokens and cosine
              similarity.
            </p>
          </Panel>
          <Panel title="Comparison charts">
            <p className="m-0 text-sm text-[var(--muted)]">
              Within vs between means and Δ by word — only from saved metrics.
            </p>
          </Panel>
        </div>
      ) : null}
    </div>
  )
}
