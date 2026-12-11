import { useQuery } from '@tanstack/react-query'
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { fetchStageAnalysis } from '../../services/inceApi'

export function InceStageAnalysis() {
  const analysis = useQuery({ queryKey: ['ince-stage-analysis'], queryFn: fetchStageAnalysis })
  const data = analysis.data
  const byStage = (data?.performance_by_stage || {}) as Record<
    string,
    { n: number; mean: number | null; distribution: Record<string, number>; ceiling_share_of_2s: number | null }
  >

  const chartData = Object.entries(byStage).map(([capacity, row]) => ({
    capacity: capacity.replaceAll('_', ' '),
    mean: row.mean,
    n: row.n,
    score0: row.distribution?.['0'] || 0,
    score1: row.distribution?.['1'] || 0,
    score2: row.distribution?.['2'] || 0,
  }))

  return (
    <div className="space-y-6">
      <p className="m-0 text-sm text-[var(--muted)]">
        Descriptive summaries only. Not percentages of understanding. No significance testing.
      </p>
      <p className="m-0 text-sm">
        Trials in scope: {String(data?.trial_count ?? '…')} · Researcher-confirmed:{' '}
        {String(data?.researcher_confirmed_trials ?? '…')} · Preliminary-only:{' '}
        {String(data?.preliminary_scored_trials ?? '…')}
      </p>

      <div className="h-80 rounded-xl border border-[var(--border)] p-3">
        <h3 className="mt-0 mb-2 text-sm font-medium">Score distributions by stage (counts)</h3>
        <ResponsiveContainer width="100%" height="90%">
          <BarChart data={chartData}>
            <CartesianGrid strokeDasharray="3 3" opacity={0.3} />
            <XAxis dataKey="capacity" tick={{ fontSize: 10 }} interval={0} angle={-20} textAnchor="end" height={70} />
            <YAxis allowDecimals={false} />
            <Tooltip />
            <Bar dataKey="score0" stackId="a" fill="#a3433f" name="0" />
            <Bar dataKey="score1" stackId="a" fill="#8a6d3b" name="1" />
            <Bar dataKey="score2" stackId="a" fill="#2f6b5a" name="2" />
          </BarChart>
        </ResponsiveContainer>
      </div>

      <section className="space-y-2">
        <h2 className="m-0 font-serif text-2xl">Stage table (n + mean + distribution)</h2>
        <div className="overflow-x-auto rounded-xl border border-[var(--border)]">
          <table className="min-w-full text-left text-sm">
            <thead className="bg-[var(--sidebar)] text-[var(--muted)]">
              <tr>
                <th className="px-3 py-2">Stage</th>
                <th className="px-3 py-2">n</th>
                <th className="px-3 py-2">mean</th>
                <th className="px-3 py-2">0 / 1 / 2</th>
                <th className="px-3 py-2">share of 2s</th>
              </tr>
            </thead>
            <tbody>
              {Object.entries(byStage).map(([cap, row]) => (
                <tr key={cap} className="border-t border-[var(--border)]">
                  <td className="px-3 py-2">{cap}</td>
                  <td className="px-3 py-2 tabular-nums">{row.n}</td>
                  <td className="px-3 py-2 tabular-nums">
                    {row.mean == null ? '—' : row.mean.toFixed(2)}
                  </td>
                  <td className="px-3 py-2 tabular-nums">
                    {row.distribution?.['0'] || 0} / {row.distribution?.['1'] || 0} /{' '}
                    {row.distribution?.['2'] || 0}
                  </td>
                  <td className="px-3 py-2 tabular-nums">
                    {row.ceiling_share_of_2s == null
                      ? '—'
                      : `${Math.round(row.ceiling_share_of_2s * 100)}%`}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section className="space-y-2">
        <h2 className="m-0 font-serif text-2xl">Potential ceiling effects</h2>
        <pre className="overflow-auto rounded-xl bg-[var(--sidebar)] p-3 text-xs">
          {JSON.stringify(data?.potential_ceiling_effects || [], null, 2)}
        </pre>
      </section>

      <section className="space-y-2">
        <h2 className="m-0 font-serif text-2xl">Familiar vs invented (by stage)</h2>
        <pre className="max-h-96 overflow-auto rounded-xl bg-[var(--sidebar)] p-3 text-xs">
          {JSON.stringify(data?.familiar_vs_invented_by_stage || {}, null, 2)}
        </pre>
      </section>

      <section className="space-y-2">
        <h2 className="m-0 font-serif text-2xl">Examples requiring researcher interpretation</h2>
        <pre className="overflow-auto rounded-xl bg-[var(--sidebar)] p-3 text-xs">
          {JSON.stringify(data?.examples_requiring_researcher_interpretation || [], null, 2)}
        </pre>
      </section>
    </div>
  )
}
