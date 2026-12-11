import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import {
  fetchExperiment,
  fetchExperiments,
  fetchTrial,
  saveCommitments,
} from '../../services/inceApi'

const STATUSES = [
  'newly_asserted',
  'conditionally_endorsed',
  'previously_endorsed',
  'challenged',
  'retracted',
  'maintained',
  'unsupported',
  'incompatible',
  'uncertain',
]

export function InceCommitments() {
  const [params] = useSearchParams()
  const queryClient = useQueryClient()
  const experiments = useQuery({ queryKey: ['ince-experiments'], queryFn: fetchExperiments })
  const experimentId = params.get('experiment') || String(experiments.data?.[0]?.experiment_id || '')
  const detail = useQuery({
    queryKey: ['ince-experiment', experimentId],
    queryFn: () => fetchExperiment(experimentId),
    enabled: Boolean(experimentId),
  })
  const [trialId, setTrialId] = useState('')
  const activeTrialId = trialId || String(detail.data?.trials?.[0]?.trial_id || '')
  const trialDetail = useQuery({
    queryKey: ['ince-trial', experimentId, activeTrialId],
    queryFn: () => fetchTrial(experimentId, activeTrialId),
    enabled: Boolean(experimentId && activeTrialId),
  })

  const [claim, setClaim] = useState('')
  const [status, setStatus] = useState('conditionally_endorsed')
  const [source, setSource] = useState('researcher_attributed')
  const [stageId, setStageId] = useState('material_inference')
  const [explicitText, setExplicitText] = useState('')

  const existing = ((trialDetail.data?.commitments?.entries || []) as Record<string, string>[]) || []

  const saveMut = useMutation({
    mutationFn: () =>
      saveCommitments(experimentId, activeTrialId, [
        ...existing,
        {
          stage_id: stageId,
          claim,
          status,
          source,
          explicit_text: explicitText,
          notes: '',
        },
      ]),
    onSuccess: () => {
      setClaim('')
      setExplicitText('')
      queryClient.invalidateQueries({ queryKey: ['ince-trial', experimentId, activeTrialId] })
    },
  })

  return (
    <div className="space-y-6">
      <p className="m-0 text-sm text-[var(--muted)]">
        Distinguish the model&apos;s explicit statements from commitments attributed by the
        researcher. Tracking is a research aid, not automatic proof of scorekeeping.
      </p>

      <div className="flex flex-wrap gap-3">
        <label className="text-sm">
          Trial
          <select
            className="mt-1 block rounded-lg border border-[var(--border)] bg-transparent px-3 py-2"
            value={activeTrialId}
            onChange={(e) => setTrialId(e.target.value)}
          >
            {(detail.data?.trials || []).map((t) => (
              <option key={String(t.trial_id)} value={String(t.trial_id)}>
                {String(t.trial_id)}
              </option>
            ))}
          </select>
        </label>
      </div>

      <div className="space-y-2">
        {existing.length === 0 ? (
          <p className="text-sm text-[var(--muted)]">No commitment annotations yet.</p>
        ) : (
          existing.map((entry, idx) => (
            <article key={idx} className="rounded-xl border border-[var(--border)] px-4 py-3 text-sm">
              <p className="m-0 font-medium">{entry.claim}</p>
              <p className="m-0 text-[var(--muted)]">
                {entry.status} · {entry.source} · stage {entry.stage_id}
              </p>
              {entry.explicit_text ? (
                <p className="mt-1 mb-0 text-[var(--muted)]">Explicit: {entry.explicit_text}</p>
              ) : null}
            </article>
          ))
        )}
      </div>

      <form
        className="grid gap-3 rounded-xl border border-[var(--border)] p-4 md:grid-cols-2"
        onSubmit={(e) => {
          e.preventDefault()
          if (!claim.trim()) return
          saveMut.mutate()
        }}
      >
        <label className="text-sm md:col-span-2">
          Claim
          <input
            className="mt-1 w-full rounded-lg border border-[var(--border)] bg-transparent px-3 py-2"
            value={claim}
            onChange={(e) => setClaim(e.target.value)}
            required
          />
        </label>
        <label className="text-sm">
          Status
          <select
            className="mt-1 w-full rounded-lg border border-[var(--border)] bg-transparent px-3 py-2"
            value={status}
            onChange={(e) => setStatus(e.target.value)}
          >
            {STATUSES.map((s) => (
              <option key={s} value={s}>
                {s}
              </option>
            ))}
          </select>
        </label>
        <label className="text-sm">
          Source
          <select
            className="mt-1 w-full rounded-lg border border-[var(--border)] bg-transparent px-3 py-2"
            value={source}
            onChange={(e) => setSource(e.target.value)}
          >
            <option value="model_explicit">Model explicit statement</option>
            <option value="researcher_attributed">Researcher-attributed commitment</option>
          </select>
        </label>
        <label className="text-sm">
          Stage id
          <input
            className="mt-1 w-full rounded-lg border border-[var(--border)] bg-transparent px-3 py-2"
            value={stageId}
            onChange={(e) => setStageId(e.target.value)}
          />
        </label>
        <label className="text-sm">
          Explicit text (optional)
          <input
            className="mt-1 w-full rounded-lg border border-[var(--border)] bg-transparent px-3 py-2"
            value={explicitText}
            onChange={(e) => setExplicitText(e.target.value)}
          />
        </label>
        <div className="md:col-span-2">
          <button
            type="submit"
            className="rounded-full bg-[var(--accent)] px-4 py-2 text-sm text-[var(--on-accent)]"
            disabled={saveMut.isPending}
          >
            Add annotation
          </button>
        </div>
      </form>
    </div>
  )
}
