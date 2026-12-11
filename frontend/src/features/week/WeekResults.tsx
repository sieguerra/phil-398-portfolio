import { useQuery } from '@tanstack/react-query'
import { useMemo, useState } from 'react'
import { useOutletContext } from 'react-router-dom'
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Scatter,
  ScatterChart,
  Tooltip,
  XAxis,
  YAxis,
  Legend,
} from 'recharts'
import { Panel } from '../../components/ui/Panel'
import { fetchRun, listRuns } from '../../services/week1Api'

type Ctx = { week: number }

const SENSE_COLORS: Record<string, string> = {
  financial_institution: '#2f5d50',
  river_edge: '#6b8cae',
  flying_mammal: '#8b5a2b',
  sports_equipment: '#b08d57',
  bird: '#4a7c59',
  construction_machine: '#7a6f5d',
}

export function WeekResults() {
  const { week } = useOutletContext<Ctx>()
  const [word, setWord] = useState<'bank' | 'bat' | 'crane'>('bank')
  const [selectedRun, setSelectedRun] = useState<string | null>(
    () => localStorage.getItem('lml-week1-active-run'),
  )

  const runsQuery = useQuery({
    queryKey: ['week1-runs'],
    queryFn: listRuns,
    enabled: week === 1,
  })

  const runId =
    selectedRun ??
    (runsQuery.data?.runs.find((r) => r.status === 'completed')
      ?.run_id as string | undefined)

  const runQuery = useQuery({
    queryKey: ['week1-run', runId],
    queryFn: () => fetchRun(runId!),
    enabled: week === 1 && Boolean(runId),
  })

  const run = runQuery.data
  const summary = run?.summary as
    | {
        macro_delta_bert: number
        macro_delta_word2vec: number
        per_word_bert: Record<
          string,
          {
            mean_within: number
            mean_between: number
            delta: number
            n_within_pairs: number
            n_between_pairs: number
          }
        >
      }
    | undefined

  const barData = useMemo(() => {
    if (!summary) return []
    return (['bank', 'bat', 'crane'] as const).map((w) => ({
      word: w,
      within: summary.per_word_bert[w]?.mean_within,
      between: summary.per_word_bert[w]?.mean_between,
      delta: summary.per_word_bert[w]?.delta,
    }))
  }, [summary])

  const heatmap = (run?.heatmaps as Record<string, { labels: string[]; matrix: (number | null)[][] }>)?.[
    word
  ]

  const pcaPoints = (
    (run?.pca as { points: Array<Record<string, unknown>>; disclaimer?: string })
      ?.points ?? []
  ).filter((p) => p.word === word)

  if (week !== 1) {
    return (
      <Panel title="Results">
        <p className="m-0 text-sm text-[var(--muted)]">No experiment module.</p>
      </Panel>
    )
  }

  if (!runId || !run || run.status !== 'completed') {
    return (
      <Panel title="Results explorer">
        <div
          className="rounded-md border border-dashed border-[var(--border)] px-3 py-10 text-center text-sm text-[var(--muted)]"
          role="status"
        >
          Empty state — no completed run. Prepare models and run Experiment 01
          first. Results never invent metrics.
        </div>
        {(runsQuery.data?.runs ?? []).length > 0 ? (
          <ul className="mt-4 list-none space-y-1 p-0 text-sm">
            {(runsQuery.data?.runs ?? []).map((r) => (
              <li key={String(r.run_id)}>
                <button
                  type="button"
                  className="text-[var(--accent)]"
                  onClick={() => {
                    setSelectedRun(String(r.run_id))
                    localStorage.setItem('lml-week1-active-run', String(r.run_id))
                  }}
                >
                  {String(r.run_id)} · {String(r.status)}
                </button>
              </li>
            ))}
          </ul>
        ) : null}
      </Panel>
    )
  }

  return (
    <div className="space-y-4">
      <Panel title="Run overview">
        <div className="grid gap-2 text-sm sm:grid-cols-2">
          <div>
            <strong>Run</strong> <code>{String(run.run_id)}</code>
          </div>
          <div>
            <strong>BERT</strong> {String((run.models as { bert?: string })?.bert)}{' '}
            layer {(run.models as { bert_layer?: number })?.bert_layer}
          </div>
          <div>
            <strong>Macro Δ (BERT)</strong>{' '}
            {summary ? summary.macro_delta_bert.toFixed(4) : '—'}
          </div>
          <div>
            <strong>Macro Δ (Word2Vec)</strong>{' '}
            {summary ? summary.macro_delta_word2vec.toFixed(4) : '—'}
          </div>
        </div>
        <p className="mb-0 mt-3 text-xs text-[var(--muted)]">
          {String(run.limitation)}
        </p>
      </Panel>

      <Panel title="Within vs between (BERT)">
        <div className="h-64 w-full">
          <ResponsiveContainer>
            <BarChart data={barData}>
              <CartesianGrid strokeDasharray="3 3" opacity={0.3} />
              <XAxis dataKey="word" />
              <YAxis domain={[0, 1]} />
              <Tooltip />
              <Legend />
              <Bar dataKey="within" name="Mean within-sense" fill="#2f5d50" />
              <Bar dataKey="between" name="Mean between-sense" fill="#8a8578" />
            </BarChart>
          </ResponsiveContainer>
        </div>
        <div className="mt-2 flex flex-wrap gap-3 text-sm">
          {barData.map((d) => (
            <span key={d.word} className="rounded-full border border-[var(--border)] px-3 py-1">
              {d.word} Δ={d.delta?.toFixed(3)} (pairs 56/64)
            </span>
          ))}
        </div>
      </Panel>

      <div className="flex flex-wrap gap-2">
        {(['bank', 'bat', 'crane'] as const).map((w) => (
          <button
            key={w}
            type="button"
            className={`rounded-md border px-3 py-1.5 text-sm ${
              word === w
                ? 'border-[var(--accent)] text-[var(--accent)]'
                : 'border-[var(--border)]'
            }`}
            onClick={() => setWord(w)}
          >
            {w}
          </button>
        ))}
      </div>

      <Panel title={`Similarity heatmap — ${word}`}>
        {heatmap ? (
          <div className="overflow-auto">
            <table className="border-collapse text-[10px]">
              <tbody>
                {heatmap.matrix.map((row, i) => (
                  <tr key={heatmap.labels[i]}>
                    {row.map((val, j) => {
                      const v = val ?? 0
                      const intensity = Math.max(0, Math.min(1, (v + 1) / 2))
                      const bg = `color-mix(in srgb, var(--accent) ${Math.round(
                        intensity * 85,
                      )}%, var(--card))`
                      return (
                        <td
                          key={`${i}-${j}`}
                          title={`${heatmap.labels[i]} × ${heatmap.labels[j]}: ${
                            val == null ? '—' : val.toFixed(3)
                          }`}
                          style={{
                            width: 18,
                            height: 18,
                            background: i === j ? 'var(--border)' : bg,
                          }}
                        />
                      )
                    })}
                  </tr>
                ))}
              </tbody>
            </table>
            <p className="mt-2 mb-0 text-xs text-[var(--muted)]">
              Hover cells for sentence pair IDs and cosine values. Axes ordered by
              sense.
            </p>
          </div>
        ) : (
          <p className="m-0 text-sm text-[var(--muted)]">No heatmap.</p>
        )}
      </Panel>

      <Panel title={`PCA of BERT vectors — ${word}`}>
        <div className="h-72 w-full">
          <ResponsiveContainer>
            <ScatterChart>
              <CartesianGrid strokeDasharray="3 3" opacity={0.3} />
              <XAxis type="number" dataKey="x" name="PC1" />
              <YAxis type="number" dataKey="y" name="PC2" />
              <Tooltip
                cursor={{ strokeDasharray: '3 3' }}
                content={({ payload }) => {
                  const p = payload?.[0]?.payload as
                    | { sentence?: string; sense_label?: string }
                    | undefined
                  if (!p) return null
                  return (
                    <div className="max-w-xs rounded border border-[var(--border)] bg-[var(--card)] p-2 text-xs">
                      <div>{p.sense_label}</div>
                      <div>{p.sentence}</div>
                    </div>
                  )
                }}
              />
              {Object.entries(SENSE_COLORS).map(([sense, color]) => {
                const data = pcaPoints.filter((p) => String(p.sense) === sense)
                if (data.length === 0) return null
                return (
                  <Scatter
                    key={sense}
                    name={sense}
                    data={data}
                    fill={color}
                  />
                )
              })}
            </ScatterChart>
          </ResponsiveContainer>
        </div>
        <p className="mb-0 mt-2 text-xs text-[var(--muted)]">
          {(run.pca as { disclaimer?: string })?.disclaimer}
        </p>
      </Panel>
    </div>
  )
}
