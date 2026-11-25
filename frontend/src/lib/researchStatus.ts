export type ExperimentStatus =
  | 'not_started'
  | 'designing'
  | 'ready'
  | 'running'
  | 'analyzing'
  | 'completed'
  | 'failed'

export const STATUS_LABELS: Record<ExperimentStatus, string> = {
  not_started: 'Not Started',
  designing: 'Designing',
  ready: 'Ready',
  running: 'Running',
  analyzing: 'Analyzing',
  completed: 'Completed',
  failed: 'Failed',
}

/** Default status — never invent Completed without a persisted successful run. */
export function defaultWeekStatus(week: number): ExperimentStatus {
  if (week === 1) {
    const raw = localStorage.getItem('lml-week1-status')
    if (raw && raw in STATUS_LABELS) {
      return raw as ExperimentStatus
    }
    return 'not_started'
  }
  return 'not_started'
}

export function setWeek1Status(status: ExperimentStatus): void {
  // Guard: UI must not mark completed without a real run (backend later).
  if (status === 'completed') return
  localStorage.setItem('lml-week1-status', status)
}
