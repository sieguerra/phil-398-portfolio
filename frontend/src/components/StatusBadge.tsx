import {
  STATUS_LABELS,
  type ExperimentStatus,
} from '../lib/researchStatus'

const TONES: Record<ExperimentStatus, string> = {
  not_started: 'border-[var(--border)] text-[var(--muted)]',
  designing: 'border-[var(--accent)] text-[var(--accent)]',
  ready: 'border-[var(--accent)] bg-[var(--accent-soft)] text-[var(--accent)]',
  running: 'border-amber-700/40 text-amber-800 dark:text-amber-200',
  analyzing: 'border-amber-700/40 text-amber-800 dark:text-amber-200',
  completed: 'border-[var(--ok)] text-[var(--ok)]',
  failed: 'border-[var(--danger)] text-[var(--danger)]',
}

export function StatusBadge({ status }: { status: ExperimentStatus }) {
  return (
    <span
      className={`inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs tracking-wide ${TONES[status]}`}
    >
      {STATUS_LABELS[status]}
    </span>
  )
}
