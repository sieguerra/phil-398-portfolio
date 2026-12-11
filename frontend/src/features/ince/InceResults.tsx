import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useMemo, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import {
  Bar,
  BarChart,
  CartesianGrid,
  PolarAngleAxis,
  PolarGrid,
  Radar,
  RadarChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import {
  exportExperiment,
  fetchExperiment,
  fetchExperiments,
  fetchTrial,
  saveEvaluation,
  suggestScores,
} from '../../services/inceApi'

const CAPACITIES = [
  'material_inference',
  'inferential_commitment',
  'entitlement',
  'incompatibility',
  'resistance',
  'rational_revision',
  'generalization',
]

export function InceResults() {
  const [params, setParams] = useSearchParams()
  const queryClient = useQueryClient()
  const experiments = useQuery({ queryKey: ['ince-experiments'], queryFn: fetchExperiments })
  const experimentId = params.get('experiment') || String(experiments.data?.[0]?.experiment_id || '')
  const [trialId, setTrialId] = useState<string>('')

  const detail = useQuery({
    queryKey: ['ince-experiment', experimentId],
    queryFn: () => fetchExperiment(experimentId),
    enabled: Boolean(experimentId),
    refetchInterval: 5000,
  })

  const activeTrialId = trialId || String(detail.data?.trials?.[0]?.trial_id || '')
  const trialDetail = useQuery({
    queryKey: ['ince-trial', experimentId, activeTrialId],
    queryFn: () => fetchTrial(experimentId, activeTrialId),
    enabled: Boolean(experimentId && activeTrialId),
  })

  const conditionBars = useMemo(() => {
    const trials = detail.data?.trials || []
    const groups: Record<string, number[]> = {}
    for (const trial of trials) {
      const evaluation = undefined as undefined
      void evaluation
      const condition = String(trial.condition || 'unknown')
      // Scores live in separate evaluation fetch; use placeholder from local trial eval if embedded later.
      groups[condition] = groups[condition] || []
    }
    // Build from fetched trial evaluations lazily via stage heatmap instead.
    return Object.keys(groups).map((condition) => ({ condition, mean: null as number | null }))
  }, [detail.data])

  const radarData = useMemo(() => {
    const scores = (trialDetail.data?.evaluation?.stage_scores || {}) as Record<
      string,
      { score: number | null; missing?: boolean; capacity?: string }
    >
    return CAPACITIES.map((capacity) => {
      const row = Object.values(scores).find((s) => s.capacity === capacity)
      return {
        capacity: capacity.replaceAll('_', ' '),
        score: row && !row.missing && row.score != null ? row.score : null,
      }
    })
  }, [trialDetail.data])

  const heatmap = useMemo(() => {
    const stages = (trialDetail.data?.trial?.stage_responses || []) as {
      stage_id: string
      title: string
      capacity: string
    }[]
    const scores = (trialDetail.data?.evaluation?.stage_scores || {}) as Record<
      string,
      { score: number | null; missing?: boolean }
    >
    return stages.map((s) => ({
      stage: s.title,
      score: scores[s.stage_id]?.missing ? null : scores[s.stage_id]?.score ?? null,
    }))
  }, [trialDetail.data])

  const [draftScores, setDraftScores] = useState<Record<string, number | ''>>({})
  const [notes, setNotes] = useState('')

  const saveMut = useMutation({
    mutationFn: async () => {
      const stage_scores = Object.entries(draftScores).map(([stage_id, score]) => ({
        stage_id,
        score: score === '' ? null : Number(score),
        justification: notes,
        notes: '',
        alternative_explanations: '',
        evidential_limitations: '',
      }))
      return saveEvaluation(experimentId, activeTrialId, {
        stage_scores,
        overall_notes: notes,
        qualitative_normative_notes: '',
        confirmed_by_researcher: true,
      })
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['ince-trial', experimentId, activeTrialId] })
    },
  })

  const suggestMut = useMutation({
    mutationFn: () => suggestScores(experimentId, activeTrialId),
    onSuccess: () =>
      queryClient.invalidateQueries({ queryKey: ['ince-trial', experimentId, activeTrialId] }),
  })

  const exportMut = useMutation({
    mutationFn: () => exportExperiment(experimentId),
  })

  return (
    <div className="space-y-8">
      <div className="flex flex-wrap items-end gap-3">
        <label className="text-sm">
          Experiment
          <select
            className="mt-1 block rounded-lg border border-[var(--border)] bg-transparent px-3 py-2"
            value={experimentId}
            onChange={(e) => {
              setParams({ experiment: e.target.value })
              setTrialId('')
            }}
          >
            {(experiments.data || []).map((exp) => (
              <option key={String(exp.experiment_id)} value={String(exp.experiment_id)}>
                {String(exp.experiment_id)} ({String(exp.status)})
              </option>
            ))}
          </select>
        </label>
        <label className="text-sm">
          Trial
          <select
            className="mt-1 block rounded-lg border border-[var(--border)] bg-transparent px-3 py-2"
            value={activeTrialId}
            onChange={(e) => setTrialId(e.target.value)}
          >
            {(detail.data?.trials || []).map((t) => (
              <option key={String(t.trial_id)} value={String(t.trial_id)}>
                {String(t.label || t.model)} · {String(t.condition)} · {String(t.status)}
              </option>
            ))}
          </select>
        </label>
        <button
          type="button"
          className="rounded-full border border-[var(--border)] px-4 py-2 text-sm"
          onClick={() => exportMut.mutate()}
          disabled={!experimentId || exportMut.isPending}
        >
          Export JSON/CSV/Markdown
        </button>
      </div>

      {exportMut.data ? (
        <p className="m-0 text-sm text-[var(--muted)]">
          Exported to <code>{exportMut.data.export_dir}</code>
        </p>
      ) : null}

      <p className="m-0 rounded-xl border border-[var(--border)] bg-[var(--accent-soft)] px-4 py-3 text-sm">
        Scores are labeled as <strong>observable inferential and normative-response performance</strong>.
        They are not a percentage of genuine understanding. Missing evaluations are not zeros.
      </p>

      {trialDetail.data?.trial?.synthetic_example ? (
        <p className="m-0 rounded-xl border border-[var(--danger)] px-4 py-3 text-sm text-[var(--danger)]">
          SYNTHETIC EXAMPLE DATA (mock provider) — exclude from actual experimental results.
        </p>
      ) : null}

      <section className="grid gap-6 lg:grid-cols-2">
        <div className="h-72 rounded-xl border border-[var(--border)] p-3">
          <h3 className="mt-0 mb-2 text-sm font-medium">Capacity radar (selected trial)</h3>
          <ResponsiveContainer width="100%" height="90%">
            <RadarChart data={radarData.filter((d) => d.score != null)}>
              <PolarGrid />
              <PolarAngleAxis dataKey="capacity" tick={{ fontSize: 10 }} />
              <Radar dataKey="score" stroke="var(--accent)" fill="var(--accent)" fillOpacity={0.25} />
              <Tooltip />
            </RadarChart>
          </ResponsiveContainer>
        </div>
        <div className="h-72 rounded-xl border border-[var(--border)] p-3">
          <h3 className="mt-0 mb-2 text-sm font-medium">Stage heatmap (selected trial)</h3>
          <ResponsiveContainer width="100%" height="90%">
            <BarChart data={heatmap}>
              <CartesianGrid strokeDasharray="3 3" opacity={0.3} />
              <XAxis dataKey="stage" hide />
              <YAxis domain={[0, 2]} ticks={[0, 1, 2]} />
              <Tooltip />
              <Bar dataKey="score" fill="var(--accent)" />
            </BarChart>
          </ResponsiveContainer>
          <p className="m-0 text-xs text-[var(--muted)]">
            Unevaluated stages omitted from filled bars (not plotted as zero).
          </p>
        </div>
      </section>

      <section className="space-y-3">
        <div className="flex flex-wrap items-center gap-3">
          <h2 className="m-0 font-serif text-2xl">Manual scoring</h2>
          <button
            type="button"
            className="rounded-full border border-[var(--border)] px-3 py-1.5 text-sm"
            onClick={() => suggestMut.mutate()}
          >
            Optional AI suggestions
          </button>
        </div>
        {suggestMut.data ? (
          <p className="m-0 text-xs text-[var(--muted)]">
            Suggestions are preliminary only and distinct from researcher-confirmed evaluations.
          </p>
        ) : null}
        <div className="space-y-3">
          {((trialDetail.data?.trial?.stage_responses || []) as { stage_id: string; title: string; raw_response: string; user_prompt: string }[]).map(
            (stage) => (
              <article key={stage.stage_id} className="rounded-xl border border-[var(--border)] p-4">
                <h3 className="mt-0 mb-2 text-base font-semibold">{stage.title}</h3>
                <p className="m-0 text-xs text-[var(--muted)]">Prompt</p>
                <p className="mt-1 text-sm">{stage.user_prompt}</p>
                <p className="mb-1 text-xs text-[var(--muted)]">Raw response</p>
                <pre className="max-h-48 overflow-auto whitespace-pre-wrap rounded-lg bg-[var(--sidebar)] p-3 text-sm">
                  {stage.raw_response}
                </pre>
                <label className="mt-3 block text-sm">
                  Score (blank = unevaluated, not zero)
                  <select
                    className="mt-1 rounded-lg border border-[var(--border)] bg-transparent px-2 py-1"
                    value={draftScores[stage.stage_id] ?? ''}
                    onChange={(e) =>
                      setDraftScores((prev) => ({
                        ...prev,
                        [stage.stage_id]: e.target.value === '' ? '' : Number(e.target.value),
                      }))
                    }
                  >
                    <option value="">Unevaluated</option>
                    <option value={0}>0</option>
                    <option value={1}>1</option>
                    <option value={2}>2</option>
                  </select>
                </label>
              </article>
            ),
          )}
        </div>
        <label className="block text-sm">
          Researcher notes / justification
          <textarea
            className="mt-1 w-full rounded-lg border border-[var(--border)] bg-transparent px-3 py-2"
            rows={3}
            value={notes}
            onChange={(e) => setNotes(e.target.value)}
          />
        </label>
        <button
          type="button"
          className="rounded-full bg-[var(--accent)] px-4 py-2 text-sm text-[var(--on-accent)] disabled:opacity-40"
          disabled={saveMut.isPending || !activeTrialId}
          onClick={() => saveMut.mutate()}
        >
          Save researcher evaluation
        </button>
        {trialDetail.data?.evaluation?.total_score != null ? (
          <p className="text-sm">
            Observable performance total:{' '}
            <span className="font-semibold tabular-nums">
              {String(trialDetail.data.evaluation.total_score)} / 14
            </span>
          </p>
        ) : (
          <p className="text-sm text-[var(--muted)]">Total unavailable until all seven stages are scored.</p>
        )}
      </section>

      <section className="space-y-2">
        <h2 className="m-0 font-serif text-2xl">Conversation timeline</h2>
        <ol className="m-0 space-y-3">
          {((trialDetail.data?.trial?.stage_responses || []) as { title: string; capacity: string }[]).map(
            (stage, idx) => (
              <li key={idx} className="rounded-lg border border-[var(--border)] px-3 py-2 text-sm">
                <span className="text-[var(--muted)]">Stage {idx + 1}</span> · {stage.title}{' '}
                <span className="text-[var(--muted)]">({stage.capacity})</span>
              </li>
            ),
          )}
        </ol>
      </section>

      {/* silence unused for now while conditionMeans rely on full eval aggregation later */}
      {conditionBars.length === 0 ? null : null}
    </div>
  )
}
