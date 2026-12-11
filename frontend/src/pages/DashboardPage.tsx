import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useEffect, useState, type ReactNode } from 'react'
import { Link } from 'react-router-dom'
import { ArrowRight, Check, Loader2 } from 'lucide-react'
import {
  fetchRun,
  fetchRunProgress,
  fetchWeek1ModelStatus,
  listRuns,
  prepareWeek1Models,
  startWeek1Run,
} from '../services/week1Api'

const WORDS = [
  { word: 'bank', example: 'a river bank vs. a money bank' },
  { word: 'bat', example: 'the animal vs. the baseball bat' },
  { word: 'crane', example: 'the bird vs. the construction machine' },
] as const

type WordSummary = { mean_within: number; mean_between: number; delta: number }
type RunSummary = {
  per_word_bert: Record<string, WordSummary>
  per_word_word2vec: Record<string, WordSummary>
}

function Step({
  number,
  title,
  done,
  active,
  children,
}: {
  number: number
  title: string
  done: boolean
  active: boolean
  children: ReactNode
}) {
  return (
    <section
      className={`rounded-2xl border bg-[var(--card)] p-6 shadow-[0_1px_2px_rgba(0,0,0,0.04)] transition-opacity ${
        active ? 'border-[var(--accent)]/40' : 'border-[var(--border)]'
      } ${!active && !done ? 'opacity-60' : ''}`}
    >
      <div className="flex items-start gap-4">
        <span
          className={`flex h-9 w-9 shrink-0 items-center justify-center rounded-full text-sm font-semibold ${
            done
              ? 'bg-[var(--accent)] text-[var(--on-accent)]'
              : 'border border-[var(--border)] text-[var(--muted)]'
          }`}
        >
          {done ? <Check className="h-4 w-4" /> : number}
        </span>
        <div className="min-w-0 flex-1 space-y-3">
          <h2 className="m-0 text-lg font-semibold">{title}</h2>
          {children}
        </div>
      </div>
    </section>
  )
}

function ScoreBar({ label, value, strong }: { label: string; value: number; strong?: boolean }) {
  const pct = Math.max(0, Math.min(100, Math.round(value * 100)))
  return (
    <div className="space-y-1">
      <div className="flex justify-between text-sm">
        <span className="text-[var(--muted)]">{label}</span>
        <span className="font-medium tabular-nums">{pct}</span>
      </div>
      <div className="h-2.5 overflow-hidden rounded-full bg-[var(--hover)]">
        <div
          className={`h-full rounded-full ${strong ? 'bg-[var(--accent)]' : 'bg-[var(--muted)]/50'}`}
          style={{ width: `${pct}%` }}
        />
      </div>
    </div>
  )
}

const primaryBtn =
  'inline-flex items-center gap-2 rounded-full bg-[var(--accent)] px-5 py-2.5 text-sm font-medium text-[var(--on-accent)] shadow-sm transition hover:opacity-90 disabled:cursor-not-allowed disabled:opacity-40'

const secondaryBtn =
  'inline-flex items-center gap-2 rounded-full border border-[var(--border)] px-5 py-2.5 text-sm font-medium transition hover:bg-[var(--hover)] disabled:cursor-not-allowed disabled:opacity-40'

export function DashboardPage() {
  const queryClient = useQueryClient()
  const [startedRunId, setStartedRunId] = useState<string | null>(null)

  const models = useQuery({
    queryKey: ['week1-models'],
    queryFn: fetchWeek1ModelStatus,
    refetchInterval: (q) =>
      q.state.data?.preparation?.status === 'running' ? 2000 : 10000,
  })

  const runs = useQuery({ queryKey: ['week1-runs'], queryFn: listRuns, refetchInterval: 5000 })

  const inFlight = runs.data?.runs.find(
    (r) => r.status === 'running' || r.status === 'queued',
  )
  const activeRunId = startedRunId ?? (inFlight?.run_id as string | undefined) ?? null

  const progress = useQuery({
    queryKey: ['week1-progress', activeRunId],
    queryFn: () => fetchRunProgress(activeRunId!),
    enabled: Boolean(activeRunId),
    refetchInterval: (q) => {
      const st = q.state.data?.status
      return st === 'completed' || st === 'failed' ? false : 1000
    },
  })

  useEffect(() => {
    if (progress.data?.status === 'completed' || progress.data?.status === 'failed') {
      void queryClient.invalidateQueries({ queryKey: ['week1-runs'] })
    }
  }, [progress.data?.status, queryClient])

  const latestId = runs.data?.runs.find((r) => r.status === 'completed')?.run_id as
    | string
    | undefined
  const latest = useQuery({
    queryKey: ['week1-run', latestId],
    queryFn: () => fetchRun(latestId!),
    enabled: Boolean(latestId),
  })
  const summary = latest.data?.summary as RunSummary | undefined

  const bertReady = Boolean(models.data?.bert.ready)
  const w2vReady = Boolean(models.data?.word2vec.ready)
  const modelsReady = bertReady && w2vReady
  const preparing = models.data?.preparation?.status === 'running'
  const prepFailed = models.data?.preparation?.status === 'failed'
  const running = progress.data?.status === 'running' || progress.data?.status === 'queued'
  const hasResults = Boolean(summary)

  const prepare = useMutation({
    mutationFn: () =>
      prepareWeek1Models(!bertReady && !w2vReady ? 'both' : !bertReady ? 'bert' : 'word2vec'),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['week1-models'] }),
  })

  const start = useMutation({
    mutationFn: () => startWeek1Run(8),
    onSuccess: (data) => setStartedRunId(data.run_id),
  })

  return (
    <div className="mx-auto max-w-2xl space-y-10 pt-4">
      <aside className="rounded-2xl border border-[var(--accent)]/30 bg-[var(--accent-soft)] px-5 py-4">
        <p className="m-0 text-sm font-medium text-[var(--accent)]">Primary experiment</p>
        <p className="mt-1 mb-2 font-serif text-xl">INCE — Brandomian inferential competence</p>
        <p className="m-0 text-sm text-[var(--muted)]">
          Multi-turn investigation of observable inferential and normative-response capacities.
          Week 1 embedding study remains available below as earlier developmental work.
        </p>
        <Link to="/ince" className={`${primaryBtn} mt-3`}>
          Open INCE workspace
          <ArrowRight className="h-4 w-4" />
        </Link>
      </aside>

      <header className="space-y-4">
        <p className="m-0 text-sm font-medium text-[var(--accent)]">Week 1 study</p>
        <h1 className="m-0 font-serif text-4xl leading-tight font-normal tracking-tight sm:text-[2.75rem]">
          Can a computer tell apart different meanings of the same word?
        </h1>
        <p className="m-0 text-lg leading-relaxed text-[var(--muted)]">
          We give a language model sentences using <strong className="text-[var(--fg)]">bank</strong>,{' '}
          <strong className="text-[var(--fg)]">bat</strong>, and{' '}
          <strong className="text-[var(--fg)]">crane</strong> in two different senses, and check
          whether it treats same-meaning uses as more alike.
        </p>
      </header>

      <div className="space-y-4">
        <Step number={1} title="Set up the models" done={modelsReady} active={!modelsReady}>
          <p className="m-0 text-[var(--muted)]">
            {modelsReady
              ? 'Both models are ready on this computer.'
              : 'A one-time download that runs on your computer. It can take a few minutes.'}
          </p>
          {!modelsReady && (
            <div className="flex flex-wrap items-center gap-3">
              <button
                type="button"
                className={primaryBtn}
                disabled={preparing || prepare.isPending}
                onClick={() => prepare.mutate()}
              >
                {preparing ? (
                  <>
                    <Loader2 className="h-4 w-4 animate-spin" /> Setting up…
                  </>
                ) : (
                  'Set up models'
                )}
              </button>
              <span className="text-sm text-[var(--muted)]">
                {bertReady ? '✓ Modern model' : 'Modern model'} ·{' '}
                {w2vReady ? '✓ Older model' : 'Older model'}
              </span>
            </div>
          )}
          {prepFailed && (
            <p className="m-0 text-sm text-[var(--danger)]">
              Setup didn’t finish. Check your internet connection and try again.
            </p>
          )}
        </Step>

        <Step
          number={2}
          title="Run the test"
          done={hasResults && !running}
          active={modelsReady && !running && !hasResults}
        >
          {running && progress.data ? (
            <div className="space-y-2">
              <div className="h-2.5 overflow-hidden rounded-full bg-[var(--hover)]">
                <div
                  className="h-full rounded-full bg-[var(--accent)] transition-all"
                  style={{ width: `${progress.data.progress}%` }}
                />
              </div>
              <p className="m-0 text-sm text-[var(--muted)]">
                Reading 48 sentences… {progress.data.progress}%
              </p>
            </div>
          ) : (
            <>
              <p className="m-0 text-[var(--muted)]">
                {hasResults
                  ? 'Done. You can run it again any time — earlier runs are kept.'
                  : 'Compares all 48 test sentences. Takes about a minute.'}
              </p>
              <button
                type="button"
                className={hasResults ? secondaryBtn : primaryBtn}
                disabled={!modelsReady || start.isPending}
                onClick={() => start.mutate()}
              >
                {hasResults ? 'Run again' : 'Run the test'}
              </button>
            </>
          )}
          {progress.data?.status === 'failed' && (
            <p className="m-0 text-sm text-[var(--danger)]">
              The run stopped with an error: {progress.data.error}
            </p>
          )}
        </Step>

        <Step number={3} title="See what we found" done={false} active={hasResults}>
          {!summary ? (
            <p className="m-0 text-[var(--muted)]">Your results will appear here after the test.</p>
          ) : (
            <div className="space-y-8">
              <p className="m-0 text-sm text-[var(--muted)]">
                Scores from 0 to 100. If a model separates meanings, the “same meaning” bar
                should be longer than “different meaning.”
              </p>

              <div className="space-y-5">
                <div>
                  <h3 className="m-0 text-base font-semibold">Modern model (uses the sentence)</h3>
                  <p className="m-0 mt-1 text-sm text-[var(--muted)]">
                    Looks at the whole sentence, so the same spelling can get different scores.
                  </p>
                </div>
                {WORDS.map(({ word, example }) => {
                  const s = summary.per_word_bert[word]
                  if (!s) return null
                  const gap = Math.round(s.delta * 100)
                  return (
                    <div key={`bert-${word}`} className="space-y-2.5">
                      <div className="flex flex-wrap items-baseline justify-between gap-2">
                        <p className="m-0 font-medium">“{word}”</p>
                        <span className="text-xs text-[var(--muted)]">{example}</span>
                      </div>
                      <ScoreBar label="Same meaning" value={s.mean_within} strong />
                      <ScoreBar label="Different meaning" value={s.mean_between} />
                      <p className="m-0 text-sm text-[var(--muted)]">
                        {gap > 0
                          ? `Same-meaning uses scored about ${gap} points higher.`
                          : 'Same- and different-meaning uses looked about the same.'}
                      </p>
                    </div>
                  )
                })}
              </div>

              <div className="space-y-5 border-t border-[var(--border)] pt-6">
                <div>
                  <h3 className="m-0 text-base font-semibold">Older model (one meaning per word)</h3>
                  <p className="m-0 mt-1 text-sm text-[var(--muted)]">
                    Gives each word one fixed picture, no matter the sentence — so it can’t
                    tell the two senses apart.
                  </p>
                </div>
                {WORDS.map(({ word }) => {
                  const s = summary.per_word_word2vec[word]
                  if (!s) return null
                  return (
                    <div key={`w2v-${word}`} className="space-y-2.5">
                      <p className="m-0 font-medium">“{word}”</p>
                      <ScoreBar label="Same meaning" value={s.mean_within} />
                      <ScoreBar label="Different meaning" value={s.mean_between} />
                      <p className="m-0 text-sm text-[var(--muted)]">
                        Both bars are the same — gap of 0.
                      </p>
                    </div>
                  )
                })}
              </div>

              <p className="m-0 rounded-xl bg-[var(--hover)] px-4 py-3 text-sm text-[var(--muted)]">
                A pattern in the numbers is not proof that either model <em>understands</em>{' '}
                words — that’s the philosophical question.
              </p>
              <Link
                to="/weeks/1/results"
                className="inline-flex items-center gap-1 text-sm font-medium text-[var(--accent)] no-underline"
              >
                Explore detailed charts <ArrowRight className="h-4 w-4" />
              </Link>
            </div>
          )}
        </Step>
      </div>
    </div>
  )
}
