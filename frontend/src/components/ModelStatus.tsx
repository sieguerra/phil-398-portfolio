import { useQuery } from '@tanstack/react-query'
import { Cpu } from 'lucide-react'
import { fetchHealth } from '../services/api'

export function ModelStatus() {
  const query = useQuery({
    queryKey: ['health'],
    queryFn: fetchHealth,
    refetchInterval: 30_000,
    retry: 0,
  })

  if (query.isPending) {
    return (
      <span className="inline-flex items-center gap-1.5 text-xs text-[var(--muted)]">
        <Cpu className="h-3.5 w-3.5" aria-hidden />
        Checking device…
      </span>
    )
  }

  if (query.isError) {
    return (
      <span
        className="inline-flex items-center gap-1.5 text-xs text-[var(--danger)]"
        title="Backend unreachable"
      >
        <Cpu className="h-3.5 w-3.5" aria-hidden />
        API offline
      </span>
    )
  }

  const device = query.data.device
  return (
    <span
      className="inline-flex items-center gap-1.5 text-xs text-[var(--muted)]"
      title={device.detail}
    >
      <Cpu className="h-3.5 w-3.5 text-[var(--accent)]" aria-hidden />
      {device.preferred}
      {!device.torch_available ? ' · torch n/a' : ''}
    </span>
  )
}
