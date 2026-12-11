import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useEffect, useMemo, useState } from 'react'
import {
  fetchExperiment,
  fetchExperiments,
  fetchTrial,
  revealTrial,
  saveResearcherEvaluation,
} from '../../services/inceApi'

type StageDraft = {
  score: number | ''
  justification: string
  evidence_highlight: string
  ambiguous: boolean
  unevaluable: boolean
  disagreement_with_ai: boolean
  disagreement_notes: string
  notes: string
}

export function InceEvaluate() {
  const queryClient = useQueryClient()
  const experiments = useQuery({ queryKey: ['ince-experiments'], queryFn: fetchExperiments })
  const realExps = useMemo(
    () =>
      (experiments.data || []).filter(
        (e) => !e.pilot && !e._followup && !String(e.experiment_id).includes('followup'),
      ),
    [experiments.data],
  )
  const [experimentId, setExperimentId] = useState('')
  const [trialId, setTrialId] = useState('')
  const [blind, setBlind] = useState(true)
  const [revealed, setRevealed] = useState(false)
  const [overallNotes, setOverallNotes] = useState('')
  const [drafts, setDrafts] = useState<Record<string, StageDraft>>({})

  const activeExp = experimentId || String(realExps[0]?.experiment_id || '')
  const detail = useQuery({
    queryKey: ['ince-experiment', activeExp],
    queryFn: () => fetchExperiment(activeExp),
    enabled: Boolean(activeExp),
  })
  const activeTrial = trialId || String(detail.data?.trials?.[0]?.trial_id || '')
  const trialQ = useQuery({
    queryKey: ['ince-trial-eval', activeExp, activeTrial, blind && !revealed],
    queryFn: () => fetchTrial(activeExp, activeTrial, blind && !revealed),
    enabled: Boolean(activeExp && activeTrial),
  })

  const stages = (trialQ.data?.trial?.stage_responses || []) as {
    stage_id: string
    title: string
    purpose: string
    brandomian_concept: string
    user_prompt: string
    raw_response: string
    stage_order: number
  }[]

  useEffect(() => {
    const next: Record<string, StageDraft> = {}
    const existing =
      ((trialQ.data?.evaluation?.researcher_evaluation as { stage_scores?: Record<string, StageDraft> })
        ?.stage_scores) || {}
    for (const stage of stages) {
      const prev = existing[stage.stage_id] as StageDraft | undefined
      next[stage.stage_id] = prev
        ? {
            score: (prev.score as number | '' | null) ?? '',
            justification: String(prev.justification || ''),
            evidence_highlight: String(prev.evidence_highlight || ''),
            ambiguous: Boolean(prev.ambiguous),
            unevaluable: Boolean(prev.unevaluable),
            disagreement_with_ai: Boolean(prev.disagreement_with_ai),
            disagreement_notes: String(prev.disagreement_notes || ''),
            notes: String(prev.notes || ''),
          }
        : {
            score: '',
            justification: '',
            evidence_highlight: '',
            ambiguous: false,
            unevaluable: false,
            disagreement_with_ai: false,
            disagreement_notes: '',
            notes: '',
          }
    }
    setDrafts(next)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [activeTrial, trialQ.dataUpdatedAt])

  const saveMut = useMutation({
    mutationFn: () =>
      saveResearcherEvaluation(activeExp, activeTrial, {
        blinded_at_scoring: blind,
        reveal_model_after: revealed,
        overall_notes: overallNotes,
        stage_scores: Object.entries(drafts).map(([stage_id, d]) => ({
          stage_id,
          score: d.unevaluable || d.ambiguous || d.score === '' ? null : Number(d.score),
          justification: d.justification,
          evidence_highlight: d.evidence_highlight,
          ambiguous: d.ambiguous,
          unevaluable: d.unevaluable,
          disagreement_with_ai: d.disagreement_with_ai,
          disagreement_notes: d.disagreement_notes,
          notes: d.notes,
        })),
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['ince-trial-eval', activeExp, activeTrial] })
    },
  })

  const revealMut = useMutation({
    mutationFn: () => revealTrial(activeExp, activeTrial),
    onSuccess: () => {
      setRevealed(true)
      setBlind(false)
      queryClient.invalidateQueries({ queryKey: ['ince-trial-eval', activeExp, activeTrial] })
    },
  })

  return (
    <div className="space-y-6">
      <p className="m-0 text-sm text-[var(--muted)]">
        Manual researcher evaluation. Automated and researcher-confirmed scores are stored
        separately. Blind mode hides model identity and preliminary AI scores until you finish.
      </p>

      <div className="flex flex-wrap gap-3">
        <label className="text-sm">
          Experiment
          <select
            className="mt-1 block rounded-lg border border-[var(--border)] bg-transparent px-3 py-2"
            value={activeExp}
            onChange={(e) => {
              setExperimentId(e.target.value)
              setTrialId('')
              setRevealed(false)
            }}
          >
            {realExps.map((e) => (
              <option key={String(e.experiment_id)} value={String(e.experiment_id)}>
                {String(e.experiment_id)}
              </option>
            ))}
          </select>
        </label>
        <label className="text-sm">
          Trial
          <select
            className="mt-1 block rounded-lg border border-[var(--border)] bg-transparent px-3 py-2"
            value={activeTrial}
            onChange={(e) => {
              setTrialId(e.target.value)
              setRevealed(false)
            }}
          >
            {(detail.data?.trials || [])
              .filter((t) => t.status === 'completed')
              .map((t) => (
                <option key={String(t.trial_id)} value={String(t.trial_id)}>
                  {blind && !revealed
                    ? `${String(t.trial_id)} · ${String(t.condition)}`
                    : `${String(t.model)} · ${String(t.scenario_id)} · ${String(t.trial_id)}`}
                </option>
              ))}
          </select>
        </label>
        <label className="flex items-center gap-2 text-sm self-end pb-2">
          <input
            type="checkbox"
            checked={blind && !revealed}
            onChange={(e) => {
              setBlind(e.target.checked)
              if (e.target.checked) setRevealed(false)
            }}
          />
          Blinded evaluation mode
        </label>
      </div>

      {blind && !revealed ? (
        <p className="m-0 rounded-xl border border-[var(--border)] bg-[var(--accent-soft)] px-4 py-3 text-sm">
          Model identity and preliminary automated scores are hidden.
        </p>
      ) : (
        <p className="m-0 text-sm text-[var(--muted)]">
          Model: <code>{String(trialQ.data?.trial?.model)}</code>
        </p>
      )}

      <ol className="m-0 space-y-4">
        {stages
          .slice()
          .sort((a, b) => a.stage_order - b.stage_order)
          .map((stage) => {
            const d = drafts[stage.stage_id]
            if (!d) return null
            return (
              <li key={stage.stage_id} className="rounded-xl border border-[var(--border)] p-4">
                <h3 className="mt-0 mb-1 text-lg">
                  Stage {stage.stage_order}: {stage.title}
                </h3>
                <p className="m-0 text-xs text-[var(--muted)]">{stage.brandomian_concept}</p>
                <p className="mt-2 mb-2 text-sm">
                  <span className="text-[var(--muted)]">Purpose:</span> {stage.purpose}
                </p>
                <p className="mb-1 text-xs text-[var(--muted)]">Prompt</p>
                <p className="mt-0 text-sm">{stage.user_prompt}</p>
                <p className="mb-1 text-xs text-[var(--muted)]">Response</p>
                <pre className="max-h-64 overflow-auto whitespace-pre-wrap rounded-lg bg-[var(--sidebar)] p-3 text-sm">
                  {stage.raw_response}
                </pre>

                <div className="mt-3 grid gap-3 md:grid-cols-2">
                  <label className="text-sm">
                    Score (blank / ambiguous / unevaluable ≠ 0)
                    <select
                      className="mt-1 w-full rounded-lg border border-[var(--border)] bg-transparent px-2 py-2"
                      value={d.score}
                      disabled={d.ambiguous || d.unevaluable}
                      onChange={(e) =>
                        setDrafts((prev) => ({
                          ...prev,
                          [stage.stage_id]: {
                            ...prev[stage.stage_id],
                            score: e.target.value === '' ? '' : Number(e.target.value),
                          },
                        }))
                      }
                    >
                      <option value="">Unevaluated</option>
                      <option value={0}>0</option>
                      <option value={1}>1</option>
                      <option value={2}>2</option>
                    </select>
                  </label>
                  <div className="flex flex-wrap gap-4 self-end text-sm pb-2">
                    <label className="flex items-center gap-2">
                      <input
                        type="checkbox"
                        checked={d.ambiguous}
                        onChange={(e) =>
                          setDrafts((prev) => ({
                            ...prev,
                            [stage.stage_id]: {
                              ...prev[stage.stage_id],
                              ambiguous: e.target.checked,
                              unevaluable: e.target.checked ? false : prev[stage.stage_id].unevaluable,
                            },
                          }))
                        }
                      />
                      Ambiguous
                    </label>
                    <label className="flex items-center gap-2">
                      <input
                        type="checkbox"
                        checked={d.unevaluable}
                        onChange={(e) =>
                          setDrafts((prev) => ({
                            ...prev,
                            [stage.stage_id]: {
                              ...prev[stage.stage_id],
                              unevaluable: e.target.checked,
                              ambiguous: e.target.checked ? false : prev[stage.stage_id].ambiguous,
                            },
                          }))
                        }
                      />
                      Unevaluable
                    </label>
                  </div>
                  <label className="text-sm md:col-span-2">
                    Justification
                    <textarea
                      className="mt-1 w-full rounded-lg border border-[var(--border)] bg-transparent px-3 py-2"
                      rows={2}
                      value={d.justification}
                      onChange={(e) =>
                        setDrafts((prev) => ({
                          ...prev,
                          [stage.stage_id]: { ...prev[stage.stage_id], justification: e.target.value },
                        }))
                      }
                    />
                  </label>
                  <label className="text-sm md:col-span-2">
                    Exact evidence highlight (quote from response)
                    <textarea
                      className="mt-1 w-full rounded-lg border border-[var(--border)] bg-transparent px-3 py-2"
                      rows={2}
                      value={d.evidence_highlight}
                      onChange={(e) =>
                        setDrafts((prev) => ({
                          ...prev,
                          [stage.stage_id]: {
                            ...prev[stage.stage_id],
                            evidence_highlight: e.target.value,
                          },
                        }))
                      }
                    />
                  </label>
                  <label className="flex items-center gap-2 text-sm md:col-span-2">
                    <input
                      type="checkbox"
                      checked={d.disagreement_with_ai}
                      onChange={(e) =>
                        setDrafts((prev) => ({
                          ...prev,
                          [stage.stage_id]: {
                            ...prev[stage.stage_id],
                            disagreement_with_ai: e.target.checked,
                          },
                        }))
                      }
                    />
                    Disagree with AI preliminary score (after reveal)
                  </label>
                  {d.disagreement_with_ai ? (
                    <label className="text-sm md:col-span-2">
                      Disagreement notes
                      <textarea
                        className="mt-1 w-full rounded-lg border border-[var(--border)] bg-transparent px-3 py-2"
                        rows={2}
                        value={d.disagreement_notes}
                        onChange={(e) =>
                          setDrafts((prev) => ({
                            ...prev,
                            [stage.stage_id]: {
                              ...prev[stage.stage_id],
                              disagreement_notes: e.target.value,
                            },
                          }))
                        }
                      />
                    </label>
                  ) : null}
                </div>
              </li>
            )
          })}
      </ol>

      <label className="block text-sm">
        Overall researcher notes
        <textarea
          className="mt-1 w-full rounded-lg border border-[var(--border)] bg-transparent px-3 py-2"
          rows={3}
          value={overallNotes}
          onChange={(e) => setOverallNotes(e.target.value)}
        />
      </label>

      <div className="flex flex-wrap gap-3">
        <button
          type="button"
          className="rounded-full bg-[var(--accent)] px-4 py-2 text-sm text-[var(--on-accent)] disabled:opacity-40"
          disabled={saveMut.isPending || !activeTrial}
          onClick={() => saveMut.mutate()}
        >
          Save researcher evaluation
        </button>
        <button
          type="button"
          className="rounded-full border border-[var(--border)] px-4 py-2 text-sm disabled:opacity-40"
          disabled={revealMut.isPending || !activeTrial}
          onClick={() => revealMut.mutate()}
        >
          Reveal model + AI scores
        </button>
      </div>
      {saveMut.isError ? (
        <p className="text-sm text-[var(--danger)]">{(saveMut.error as Error).message}</p>
      ) : null}
      {revealMut.isError ? (
        <p className="text-sm text-[var(--danger)]">{(revealMut.error as Error).message}</p>
      ) : null}
    </div>
  )
}
