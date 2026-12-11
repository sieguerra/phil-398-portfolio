import { NavLink, Outlet, useParams } from 'react-router-dom'

const tabs = [
  { to: 'overview', label: 'Overview' },
  { to: 'evaluate', label: 'Manual evaluation' },
  { to: 'explorer', label: 'Transcript explorer' },
  { to: 'audit', label: 'Methodological audit' },
  { to: 'stage-analysis', label: 'Stage analysis' },
  { to: 'notebook', label: 'Phil. notebook' },
  { to: 'followup', label: 'Follow-up' },
  { to: 'professor-export', label: 'Professor export' },
  { to: 'runner', label: 'Experiment runner' },
  { to: 'results', label: 'Results' },
  { to: 'network', label: 'Inferential network' },
  { to: 'commitments', label: 'Commitment tracker' },
  { to: 'interpretation', label: 'Interpretation' },
  { to: 'journal', label: 'Research journal' },
  { to: 'architecture', label: 'LLM architecture' },
]

export function InceWorkspace() {
  const { experimentId } = useParams()

  return (
    <div className="mx-auto max-w-6xl space-y-6">
      <header className="space-y-2 border-b border-[var(--border)] pb-5">
        <p className="m-0 text-sm uppercase tracking-[0.14em] text-[var(--muted)]">
          Primary experiment
        </p>
        <h1 className="m-0 font-serif text-3xl font-semibold tracking-tight">
          Inferential & Normative Competence Experiment
        </h1>
        <p className="m-0 max-w-3xl text-[var(--muted)]">
          Observable inferential and normative-response performance under a Brandom-inspired
          rubric — not a measure of genuine understanding.
        </p>
        {experimentId ? (
          <p className="m-0 text-sm text-[var(--muted)]">
            Active experiment: <code>{experimentId}</code>
          </p>
        ) : null}
      </header>

      <nav className="flex flex-wrap gap-2" aria-label="INCE sections">
        {tabs.map((tab) => (
          <NavLink
            key={tab.to}
            to={tab.to}
            className={({ isActive }) =>
              `rounded-full px-3.5 py-1.5 text-sm no-underline transition ${
                isActive
                  ? 'bg-[var(--accent)] text-[var(--on-accent)]'
                  : 'border border-[var(--border)] text-[var(--muted)] hover:bg-[var(--hover)] hover:text-[var(--fg)]'
              }`
            }
          >
            {tab.label}
          </NavLink>
        ))}
      </nav>

      <Outlet />
    </div>
  )
}
