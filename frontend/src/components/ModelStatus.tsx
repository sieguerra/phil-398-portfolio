import { useQuery } from '@tanstack/react-query'
import { Cpu } from 'lucide-react'
import { Link } from 'react-router-dom'
import { fetchWeek1ModelStatus } from '../services/week1Api'

export function ModelStatus() {
  const query = useQuery({
    queryKey: ['week1-models'],
    queryFn: fetchWeek1ModelStatus,
    refetchInterval: 15_000,
    retry: 0,
  })

  if (query.isPending) {
    return (
      <span className="inline-flex items-center gap-1.5 text-xs text-[var(--muted)]">
        <Cpu className="h-3.5 w-3.5" aria-hidden />
        Models…
      </span>
    )
  }

  if (query.isError) {
    return (
      <span className="inline-flex items-center gap-1.5 text-xs text-[var(--danger)]">
        <Cpu className="h-3.5 w-3.5" aria-hidden />
        API offline
      </span>
    )
  }

  const bert = query.data.bert.ready
  const w2v = query.data.word2vec.ready
  const label =
    bert && w2v ? 'BERT+W2V ready' : bert ? 'BERT ready' : w2v ? 'W2V ready' : 'Prepare models'

  return (
    <Link
      to="/weeks/1/runner"
      className="inline-flex items-center gap-1.5 text-xs text-[var(--muted)] no-underline hover:text-[var(--accent)]"
      title="Week 1 local models"
    >
      <Cpu
        className={`h-3.5 w-3.5 ${bert && w2v ? 'text-[var(--accent)]' : ''}`}
        aria-hidden
      />
      {label}
    </Link>
  )
}
