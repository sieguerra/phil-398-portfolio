import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useState } from 'react'
import { createExperiment, fetchFollowupInfo, runExperimentSync } from '../../services/inceApi'

export function InceFollowup() {
  const queryClient = useQueryClient()
  const info = useQuery({ queryKey: ['ince-followup-info'], queryFn: fetchFollowupInfo })
  const [approved, setApproved] = useState(false)
  const [confirmSpend, setConfirmSpend] = useState(false)
  const [useMock, setUseMock] = useState(true)
  const [model, setModel] = useState('gpt-4.1-mini-2025-04-14')
  const [error, setError] = useState<string | null>(null)
  const [lastId, setLastId] = useState<string | null>(null)

  const runMut = useMutation({
    mutationFn: async () => {
      setError(null)
      const models = useMock
        ? [{ provider_id: 'mock', model: 'mock-ince-v1', label: 'Mock follow-up' }]
        : [{ provider_id: 'openai_compatible', model, label: model }]
      const meta = await createExperiment({
        models,
        scenario_ids: ['followup_unguided_copper'],
        trials_per_model_condition: 1,
        pilot: false,
        followup: true,
        confirm_spend: useMock ? false : confirmSpend,
        researcher_approved_paid_run: useMock ? false : approved,
        start_immediately: false,
        notes: 'Optional unguided follow-up; separate dataset.',
      })
      const id = String(meta.experiment_id)
      setLastId(id)
      await runExperimentSync(id)
      return meta
    },
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['ince-experiments'] }),
    onError: (err: Error) => setError(err.message),
  })

  return (
    <div className="space-y-5">
      <h2 className="m-0 font-serif text-2xl">Optional follow-up: less guided prompts</h2>
      <p className="m-0 text-sm text-[var(--muted)]">{String(info.data?.purpose || '')}</p>
      <p className="m-0 text-sm text-[var(--muted)]">{String(info.data?.approval_note || '')}</p>
      <ul className="m-0 list-disc pl-5 text-sm text-[var(--muted)]">
        <li>Original prompts and results are preserved.</li>
        <li>Follow-up data is stored under <code>data/runs/ince_followup/</code>.</li>
        <li>Matched unsupported vs evidence-based challenges appear in stages 5–6.</li>
      </ul>

      <div className="space-y-3 rounded-xl border border-[var(--border)] p-4">
        <label className="flex items-center gap-2 text-sm">
          <input type="checkbox" checked={useMock} onChange={(e) => setUseMock(e.target.checked)} />
          Use mock provider (no paid API)
        </label>
        {!useMock ? (
          <>
            <label className="block text-sm">
              Model id
              <input
                className="mt-1 w-full rounded-lg border border-[var(--border)] bg-transparent px-3 py-2"
                value={model}
                onChange={(e) => setModel(e.target.value)}
              />
            </label>
            <label className="flex items-center gap-2 text-sm">
              <input
                type="checkbox"
                checked={confirmSpend}
                onChange={(e) => setConfirmSpend(e.target.checked)}
              />
              Confirm spend
            </label>
            <label className="flex items-center gap-2 text-sm">
              <input
                type="checkbox"
                checked={approved}
                onChange={(e) => setApproved(e.target.checked)}
              />
              I approve this paid follow-up API run
            </label>
          </>
        ) : null}
        {error ? <p className="m-0 text-sm text-[var(--danger)]">{error}</p> : null}
        <button
          type="button"
          className="rounded-full bg-[var(--accent)] px-4 py-2 text-sm text-[var(--on-accent)] disabled:opacity-40"
          disabled={runMut.isPending || (!useMock && (!approved || !confirmSpend))}
          onClick={() => runMut.mutate()}
        >
          {runMut.isPending ? 'Running…' : 'Create & run follow-up (1 trial)'}
        </button>
        {lastId ? (
          <p className="m-0 text-sm text-[var(--muted)]">
            Follow-up experiment: <code>{lastId}</code>
          </p>
        ) : null}
      </div>
    </div>
  )
}
