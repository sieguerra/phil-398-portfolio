import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useEffect, useState } from 'react'
import { Link, useOutletContext } from 'react-router-dom'
import { Panel, btnGhost, btnPrimary } from '../../components/ui/Panel'
import type { ExperimentStatus } from '../../lib/researchStatus'
import { setWeek1Status } from '../../lib/researchStatus'
import {
  fetchRunProgress,
  fetchWeek1ModelStatus,
  listRuns,
  prepareWeek1Models,
  startWeek1Run,
} from '../../services/week1Api'

type Ctx = { week: number; status: ExperimentStatus }

export function WeekRunner() {
  const { week } = useOutletContext<Ctx>()
  const queryClient = useQueryClient()
  const [activeRunId, setActiveRunId] = useState<string | null>(null)
  const [prepareLog, setPrepareLog] = useState<string | null>(null)

  const statusQuery = useQuery({
    queryKey: ['week1-models'],
    queryFn: fetchWeek1ModelStatus,
    enabled: week === 1,
    refetchInterval: 10_000,
  })

  const runsQuery = useQuery({
    queryKey: ['week1-runs'],
    queryFn: listRuns,
    enabled: week === 1,
    refetchInterval: 5_000,
  })

  const progressQuery = useQuery({
    queryKey: ['week1-progress', activeRunId],
    queryFn: () => fetchRunProgress(activeRunId!),
    enabled: Boolean(activeRunId),
    refetchInterval: (q) => {
      const st = q.state.data?.status
      return st === 'completed' || st === 'failed' ? false : 1000
    },
  })

  useEffect(() => {
    const st = progressQuery.data?.status
    if (st === 'running' || st === 'queued') {
      setWeek1Status('running')
      window.dispatchEvent(new Event('lml-status'))
    }
    if (st === 'completed') {
      setWeek1Status('analyzing')
      window.dispatchEvent(new Event('lml-status'))
      void queryClient.invalidateQueries({ queryKey: ['week1-runs'] })
    }
    if (st === 'failed') {
      setWeek1Status('designing')
      window.dispatchEvent(new Event('lml-status'))
    }
  }, [progressQuery.data?.status, queryClient])

  const prepareMutation = useMutation({
    mutationFn: (model: 'bert' | 'word2vec' | 'both') => prepareWeek1Models(model),
    onMutate: () =>
      setPrepareLog(
        'Preparation started in the background (first BERT download ~440MB; Word2Vec trains on text8).',
      ),
    onSuccess: async () => {
      setPrepareLog('Preparation job started — watch status below.')
      await queryClient.invalidateQueries({ queryKey: ['week1-models'] })
    },
    onError: (err: Error) => setPrepareLog(err.message),
  })

  const prep = (
    statusQuery.data as { preparation?: { status?: string; message?: string; error?: string } }
  )?.preparation

  const startMutation = useMutation({
    mutationFn: () => startWeek1Run(8),
    onSuccess: (data) => {
      setActiveRunId(data.run_id)
      setWeek1Status('running')
      window.dispatchEvent(new Event('lml-status'))
    },
  })

  if (week !== 1) {
    return (
      <Panel title="Experiment runner">
        <p className="m-0 text-sm text-[var(--muted)]">
          No executable experiment module for this week.
        </p>
      </Panel>
    )
  }

  const bertReady = statusQuery.data?.bert.ready
  const w2vReady = statusQuery.data?.word2vec.ready
  const canRun = Boolean(bertReady && w2vReady)
  const progress = progressQuery.data

  return (
    <div className="space-y-4">
      <Panel title="Local models (Week 1)">
        <p className="mt-0 mb-3 text-sm text-[var(--muted)]">
          Primary: <code>google-bert/bert-base-uncased</code> (layer 8). Baseline:
          Word2Vec on text8. Both run locally via Python / Hugging Face / Gensim —
          not remote chat APIs.
        </p>
        <div className="grid gap-3 sm:grid-cols-2">
          <div className="rounded-md border border-[var(--border)] p-3">
            <p className="m-0 font-medium">Word2Vec (static)</p>
            <p className="mt-1 mb-3 text-sm text-[var(--muted)]">
              {w2vReady ? 'Ready (cached).' : 'Not prepared.'}{' '}
              {statusQuery.data?.word2vec.approx_disk}
            </p>
            <button
              type="button"
              className={btnGhost}
              disabled={prepareMutation.isPending}
              onClick={() => prepareMutation.mutate('word2vec')}
            >
              {w2vReady ? 'Reload / verify Word2Vec' : 'Prepare Word2Vec'}
            </button>
          </div>
          <div className="rounded-md border border-[var(--border)] p-3">
            <p className="m-0 font-medium">BERT base uncased</p>
            <p className="mt-1 mb-3 text-sm text-[var(--muted)]">
              {bertReady ? 'Ready (cached).' : 'Not prepared.'} Layer{' '}
              {statusQuery.data?.bert.primary_layer ?? 8}.{' '}
              {statusQuery.data?.bert.approx_disk}
            </p>
            <button
              type="button"
              className={btnGhost}
              disabled={prepareMutation.isPending}
              onClick={() => prepareMutation.mutate('bert')}
            >
              {bertReady ? 'Reload / verify BERT' : 'Prepare BERT'}
            </button>
          </div>
        </div>
        <div className="mt-3 flex flex-wrap gap-2">
          <button
            type="button"
            className={btnPrimary}
            disabled={prepareMutation.isPending}
            onClick={() => prepareMutation.mutate('both')}
          >
            Prepare both
          </button>
        </div>
        {prepareLog ? (
          <p className="mb-0 mt-3 text-sm text-[var(--muted)]" role="status">
            {prepareLog}
          </p>
        ) : null}
        {prep?.status && prep.status !== 'idle' ? (
          <p className="mb-0 mt-2 text-sm" role="status">
            Prep {prep.status}: {prep.message}
            {prep.error ? (
              <span className="text-[var(--danger)]"> — {prep.error}</span>
            ) : null}
          </p>
        ) : null}
      </Panel>

      <Panel title="Run Experiment 01">
        <p className="mt-0 mb-3 text-sm text-[var(--muted)]">
          Computes real within- vs between-sense cosine similarities for bank, bat,
          and crane. No fabricated scores.
        </p>
        <button
          type="button"
          className={btnPrimary}
          disabled={!canRun || startMutation.isPending || progress?.status === 'running'}
          title={!canRun ? 'Prepare both models first' : undefined}
          onClick={() => startMutation.mutate()}
        >
          Start experiment
        </button>
        {startMutation.isError ? (
          <p className="text-sm text-[var(--danger)]">
            {(startMutation.error as Error).message}
          </p>
        ) : null}

        {progress ? (
          <div className="mt-4 space-y-2 rounded-md border border-[var(--border)] p-3">
            <div className="flex justify-between text-sm">
              <span>
                Run <code>{progress.run_id}</code> · {progress.status}
              </span>
              <span>{progress.progress}%</span>
            </div>
            <div className="h-2 overflow-hidden rounded bg-[var(--bg)]">
              <div
                className="h-full bg-[var(--accent)] transition-all"
                style={{ width: `${progress.progress}%` }}
              />
            </div>
            <p className="m-0 text-sm text-[var(--muted)]">{progress.message}</p>
            {progress.error ? (
              <p className="m-0 text-sm text-[var(--danger)]">{progress.error}</p>
            ) : null}
            {progress.status === 'completed' ? (
              <Link
                to="/weeks/1/results"
                className="inline-block text-sm text-[var(--accent)]"
                onClick={() =>
                  localStorage.setItem('lml-week1-active-run', progress.run_id)
                }
              >
                Open results explorer →
              </Link>
            ) : null}
          </div>
        ) : null}
      </Panel>

      <Panel title="Run history">
        <ul className="m-0 list-none space-y-2 p-0 text-sm">
          {(runsQuery.data?.runs ?? []).slice(0, 8).map((run) => (
            <li
              key={String(run.run_id)}
              className="flex flex-wrap items-center justify-between gap-2 border-b border-[var(--border)] pb-2"
            >
              <span>
                <code>{String(run.run_id)}</code> · {String(run.status)}
                {run.macro_delta_bert != null
                  ? ` · BERT Δ=${Number(run.macro_delta_bert).toFixed(3)}`
                  : ''}
              </span>
              {run.status === 'completed' ? (
                <Link
                  to="/weeks/1/results"
                  className="text-[var(--accent)]"
                  onClick={() =>
                    localStorage.setItem(
                      'lml-week1-active-run',
                      String(run.run_id),
                    )
                  }
                >
                  View
                </Link>
              ) : null}
            </li>
          ))}
          {(runsQuery.data?.runs ?? []).length === 0 ? (
            <li className="text-[var(--muted)]">No runs yet.</li>
          ) : null}
        </ul>
      </Panel>
    </div>
  )
}
