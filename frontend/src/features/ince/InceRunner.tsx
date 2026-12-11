import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useMemo, useState } from 'react'
import { Link } from 'react-router-dom'
import {
  createExperiment,
  fetchExperiments,
  fetchProviders,
  fetchScenarios,
  runExperimentSync,
} from '../../services/inceApi'

const btnPrimary =
  'inline-flex items-center rounded-full bg-[var(--accent)] px-4 py-2 text-sm font-medium text-[var(--on-accent)] disabled:opacity-40'
const btnSecondary =
  'inline-flex items-center rounded-full border border-[var(--border)] px-4 py-2 text-sm disabled:opacity-40'

export function InceRunner() {
  const queryClient = useQueryClient()
  const scenarios = useQuery({ queryKey: ['ince-scenarios'], queryFn: fetchScenarios })
  const providers = useQuery({ queryKey: ['ince-providers'], queryFn: fetchProviders })
  const experiments = useQuery({
    queryKey: ['ince-experiments'],
    queryFn: fetchExperiments,
    refetchInterval: 4000,
  })

  const [modelA, setModelA] = useState({ provider_id: 'mock', model: 'mock-ince-v1', label: 'Model A' })
  const [modelB, setModelB] = useState({ provider_id: 'mock', model: 'mock-ince-v1', label: 'Model B' })
  const [scenarioIds, setScenarioIds] = useState<string[]>(['copper_familiar', 'velin_novel'])
  const [trials, setTrials] = useState(1)
  const [pilot, setPilot] = useState(true)
  const [confirmSpend, setConfirmSpend] = useState(false)
  const [temperature, setTemperature] = useState(0.2)
  const [error, setError] = useState<string | null>(null)
  const [lastId, setLastId] = useState<string | null>(null)

  const estimatedConversations = useMemo(
    () => modelCount(modelA, modelB) * scenarioIds.length * trials,
    [modelA, modelB, scenarioIds, trials],
  )

  const createMut = useMutation({
    mutationFn: async (startSync: boolean) => {
      setError(null)
      const models = [modelA, modelB].filter((m) => m.provider_id)
      const meta = await createExperiment({
        models,
        scenario_ids: scenarioIds,
        trials_per_model_condition: trials,
        temperature,
        max_tokens: 1200,
        pilot,
        confirm_spend: confirmSpend,
        start_immediately: !startSync,
        variant: 'canonical',
      })
      const id = String(meta.experiment_id)
      setLastId(id)
      if (startSync) {
        await runExperimentSync(id)
      }
      return meta
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['ince-experiments'] })
      queryClient.invalidateQueries({ queryKey: ['ince-overview'] })
    },
    onError: (err: Error) => setError(err.message),
  })

  function toggleScenario(id: string) {
    setScenarioIds((prev) =>
      prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id],
    )
  }

  return (
    <div className="space-y-8">
      <section className="space-y-4 rounded-2xl border border-[var(--border)] bg-[var(--card)] p-5">
        <h2 className="m-0 font-serif text-2xl">Configuration</h2>
        <p className="m-0 text-sm text-[var(--muted)]">
          Default full design: 2 models × 2 conditions × 3 trials = 12 conversations / 84
          responses. Start with a pilot (mock provider) before paid API runs.
        </p>

        <div className="grid gap-4 md:grid-cols-2">
          <ModelFields title="Model A" value={modelA} onChange={setModelA} providers={providers.data?.providers} />
          <ModelFields title="Model B" value={modelB} onChange={setModelB} providers={providers.data?.providers} />
        </div>

        <div>
          <p className="mb-2 text-sm font-medium">Conditions</p>
          <div className="flex flex-wrap gap-2">
            {(scenarios.data || []).map((s) => (
              <button
                key={s.id}
                type="button"
                onClick={() => toggleScenario(s.id)}
                className={`rounded-full px-3 py-1.5 text-sm ${
                  scenarioIds.includes(s.id)
                    ? 'bg-[var(--accent-soft)] text-[var(--accent)]'
                    : 'border border-[var(--border)] text-[var(--muted)]'
                }`}
              >
                {s.concept_term}
              </button>
            ))}
          </div>
        </div>

        <div className="grid gap-4 sm:grid-cols-3">
          <label className="text-sm">
            Trials per model × condition
            <input
              type="number"
              min={1}
              max={20}
              value={trials}
              onChange={(e) => setTrials(Number(e.target.value))}
              className="mt-1 w-full rounded-lg border border-[var(--border)] bg-transparent px-3 py-2"
            />
          </label>
          <label className="text-sm">
            Temperature
            <input
              type="number"
              step={0.1}
              min={0}
              max={1}
              value={temperature}
              onChange={(e) => setTemperature(Number(e.target.value))}
              className="mt-1 w-full rounded-lg border border-[var(--border)] bg-transparent px-3 py-2"
            />
          </label>
          <div className="text-sm">
            Planned conversations
            <p className="mt-2 text-2xl font-semibold tabular-nums">{estimatedConversations}</p>
          </div>
        </div>

        <div className="flex flex-wrap gap-4 text-sm">
          <label className="flex items-center gap-2">
            <input type="checkbox" checked={pilot} onChange={(e) => setPilot(e.target.checked)} />
            Pilot run (stored separately from main dataset)
          </label>
          <label className="flex items-center gap-2">
            <input
              type="checkbox"
              checked={confirmSpend}
              onChange={(e) => setConfirmSpend(e.target.checked)}
            />
            Confirm spend for non-mock providers
          </label>
        </div>

        {error ? <p className="m-0 text-sm text-[var(--danger)]">{error}</p> : null}

        <div className="flex flex-wrap gap-3">
          <button
            type="button"
            className={btnPrimary}
            disabled={createMut.isPending || scenarioIds.length === 0}
            onClick={() => createMut.mutate(true)}
          >
            {createMut.isPending ? 'Running…' : 'Run pilot / experiment (sync)'}
          </button>
          <button
            type="button"
            className={btnSecondary}
            disabled={createMut.isPending || scenarioIds.length === 0}
            onClick={() => createMut.mutate(false)}
          >
            Queue in background
          </button>
          {lastId ? (
            <Link to={`../results?experiment=${lastId}`} className="self-center text-sm text-[var(--accent)]">
              View results for {lastId}
            </Link>
          ) : null}
        </div>
      </section>

      <section className="space-y-3">
        <h2 className="m-0 font-serif text-2xl">Recent experiments</h2>
        <div className="overflow-x-auto rounded-xl border border-[var(--border)]">
          <table className="min-w-full text-left text-sm">
            <thead className="bg-[var(--sidebar)] text-[var(--muted)]">
              <tr>
                <th className="px-3 py-2 font-medium">ID</th>
                <th className="px-3 py-2 font-medium">Status</th>
                <th className="px-3 py-2 font-medium">Pilot</th>
                <th className="px-3 py-2 font-medium">Progress</th>
              </tr>
            </thead>
            <tbody>
              {(experiments.data || []).map((exp) => (
                <tr key={String(exp.experiment_id)} className="border-t border-[var(--border)]">
                  <td className="px-3 py-2">
                    <Link
                      to={`../results?experiment=${exp.experiment_id}`}
                      className="text-[var(--accent)]"
                    >
                      {String(exp.experiment_id)}
                    </Link>
                  </td>
                  <td className="px-3 py-2">{String(exp.status)}</td>
                  <td className="px-3 py-2">{exp.pilot ? 'yes' : 'no'}</td>
                  <td className="px-3 py-2 tabular-nums">
                    {String(exp.completed_trials)}/{String(exp.total_trials)}
                    {Number(exp.failed_trials) > 0 ? ` (${String(exp.failed_trials)} failed)` : ''}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  )
}

function modelCount(a: { provider_id: string }, b: { provider_id: string }) {
  return [a, b].filter((m) => m.provider_id).length
}

function ModelFields({
  title,
  value,
  onChange,
  providers,
}: {
  title: string
  value: { provider_id: string; model: string; label: string }
  onChange: (v: { provider_id: string; model: string; label: string }) => void
  providers?: { id: string; label: string }[]
}) {
  return (
    <fieldset className="space-y-2 rounded-xl border border-[var(--border)] p-3">
      <legend className="px-1 text-sm font-medium">{title}</legend>
      <label className="block text-xs text-[var(--muted)]">
        Provider
        <select
          className="mt-1 w-full rounded-lg border border-[var(--border)] bg-transparent px-2 py-2 text-sm"
          value={value.provider_id}
          onChange={(e) => onChange({ ...value, provider_id: e.target.value })}
        >
          {(providers || [{ id: 'mock', label: 'Mock' }]).map((p) => (
            <option key={p.id} value={p.id}>
              {p.label}
            </option>
          ))}
        </select>
      </label>
      <label className="block text-xs text-[var(--muted)]">
        Model id (configurable; do not hardcode availability)
        <input
          className="mt-1 w-full rounded-lg border border-[var(--border)] bg-transparent px-2 py-2 text-sm"
          value={value.model}
          onChange={(e) => onChange({ ...value, model: e.target.value })}
          placeholder="e.g. gpt-4o-mini or your local model id"
        />
      </label>
      <label className="block text-xs text-[var(--muted)]">
        Label
        <input
          className="mt-1 w-full rounded-lg border border-[var(--border)] bg-transparent px-2 py-2 text-sm"
          value={value.label}
          onChange={(e) => onChange({ ...value, label: e.target.value })}
        />
      </label>
    </fieldset>
  )
}
