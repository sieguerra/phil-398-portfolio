import { useQuery } from '@tanstack/react-query'
import { AlertCircle, CheckCircle2, KeyRound, LoaderCircle } from 'lucide-react'
import { Link } from 'react-router-dom'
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
          Start the API from <code>backend/</code> with uvicorn (see README).
        </p>
      </div>
    )
  }

  const health = query.data
  const llm = health.llm

  return (
    <div className="rounded-md border border-[var(--border)] bg-[var(--card)] p-4">
      <div className="mb-3 flex items-center gap-2 text-[var(--ok)]">
        <CheckCircle2 className="h-4 w-4" aria-hidden />
        <strong>
          {health.app} · {health.status}
        </strong>
      </div>
      <div className="flex items-start gap-2 text-sm">
        <KeyRound className="mt-0.5 h-4 w-4 shrink-0 text-[var(--accent)]" aria-hidden />
        <div>
          {llm?.configured ? (
            <>
              <div>
                LLM ready · <strong>{llm.model || 'model unset'}</strong>
              </div>
              <div className="mt-1 break-all text-[var(--muted)]">{llm.base_url}</div>
            </>
          ) : (
            <p className="m-0 text-[var(--muted)]">
              LLM API not configured.{' '}
              <Link to="/settings" className="text-[var(--accent)]">
                Add base URL &amp; key
              </Link>
            </p>
          )}
        </div>
      </div>
    </div>
  )
}
