import { useQuery } from '@tanstack/react-query'
import { Activity, AlertCircle, CheckCircle2, LoaderCircle } from 'lucide-react'
import { fetchHealth } from '../services/api'

export function HealthStatus() {
  const query = useQuery({
    queryKey: ['health'],
    queryFn: fetchHealth,
    refetchInterval: 15_000,
    retry: 1,
  })

  if (query.isPending) {
    return (
      <div className="flex items-center gap-2 text-[var(--muted)]">
        <LoaderCircle className="h-4 w-4 animate-spin" aria-hidden />
        Checking API…
      </div>
    )
  }

  if (query.isError) {
    return (
      <div
        className="rounded-md border border-[var(--border)] bg-[var(--card)] p-4"
        role="alert"
      >
        <div className="mb-1 flex items-center gap-2 text-[var(--danger)]">
          <AlertCircle className="h-4 w-4" aria-hidden />
          <strong>Backend unreachable</strong>
        </div>
        <p className="m-0 text-sm text-[var(--muted)]">
          Start the API with{' '}
          <code className="rounded bg-[var(--bg)] px-1 py-0.5 text-[0.85em]">
            uvicorn app.main:app --reload --app-dir backend
          </code>{' '}
          from the repo root (see README).
        </p>
      </div>
    )
  }

  const health = query.data
  const device = health.device

  return (
    <div className="rounded-md border border-[var(--border)] bg-[var(--card)] p-4">
      <div className="mb-3 flex items-center gap-2 text-[var(--ok)]">
        <CheckCircle2 className="h-4 w-4" aria-hidden />
        <strong>
          {health.app} · {health.status}
        </strong>
        <span className="text-sm text-[var(--muted)]">v{health.version}</span>
      </div>
      <div className="flex items-start gap-2 text-sm">
        <Activity className="mt-0.5 h-4 w-4 shrink-0 text-[var(--accent)]" aria-hidden />
        <div>
          <div>
            Preferred device: <strong>{device.preferred}</strong>
            {device.torch_available ? '' : ' (PyTorch not installed yet)'}
          </div>
          <div className="mt-1 text-[var(--muted)]">
            cpu: {String(device.devices.cpu)} · cuda:{' '}
            {String(device.devices.cuda)} · mps: {String(device.devices.mps)}
          </div>
          <p className="mt-2 mb-0 text-[var(--muted)]">{device.detail}</p>
        </div>
      </div>
    </div>
  )
}
