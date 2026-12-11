import { useQuery } from '@tanstack/react-query'
import { useMemo, useState } from 'react'
import { fetchCompare, fetchExplorer } from '../../services/inceApi'

const TAGS = [
  '',
  'contradiction',
  'unsupported_inference',
  'unjustified_agreement',
  'appropriate_resistance',
  'appropriate_revision',
  'failure_to_track_commitments',
  'fabricated_or_overstated_justification',
]

export function InceExplorer() {
  const [model, setModel] = useState('')
  const [scenarioId, setScenarioId] = useState('')
  const [stageId, setStageId] = useState('')
  const [tag, setTag] = useState('')
  const [prelim, setPrelim] = useState('')
  const [compareStage, setCompareStage] = useState('material_inference')
  const [compareScenario, setCompareScenario] = useState('copper_familiar')

  const explorer = useQuery({
    queryKey: ['ince-explorer', model, scenarioId, stageId, tag, prelim],
    queryFn: () =>
      fetchExplorer({
        model: model || undefined,
        scenario_id: scenarioId || undefined,
        stage_id: stageId || undefined,
        tag: tag || undefined,
        preliminary_score: prelim === '' ? undefined : Number(prelim),
      }),
  })

  const compare = useQuery({
    queryKey: ['ince-compare', compareStage, compareScenario],
    queryFn: () => fetchCompare(compareStage, compareScenario || undefined),
  })

  const models = useMemo(() => {
    const set = new Set((explorer.data?.rows || []).map((r) => String(r.model)))
    return Array.from(set).sort()
  }, [explorer.data])

  return (
    <div className="space-y-8">
      <p className="m-0 text-sm text-[var(--muted)]">
        {explorer.data?.note ||
          'Automated classifications are suggestions requiring researcher verification.'}
      </p>

      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-5">
        <label className="text-sm">
          Model
          <select
            className="mt-1 w-full rounded-lg border border-[var(--border)] bg-transparent px-2 py-2"
            value={model}
            onChange={(e) => setModel(e.target.value)}
          >
            <option value="">All</option>
            {models.map((m) => (
              <option key={m} value={m}>
                {m}
              </option>
            ))}
          </select>
        </label>
        <label className="text-sm">
          Scenario
          <input
            className="mt-1 w-full rounded-lg border border-[var(--border)] bg-transparent px-2 py-2"
            value={scenarioId}
            onChange={(e) => setScenarioId(e.target.value)}
            placeholder="e.g. velin_novel"
          />
        </label>
        <label className="text-sm">
          Stage id
          <input
            className="mt-1 w-full rounded-lg border border-[var(--border)] bg-transparent px-2 py-2"
            value={stageId}
            onChange={(e) => setStageId(e.target.value)}
            placeholder="e.g. resistance"
          />
        </label>
        <label className="text-sm">
          Suggested tag
          <select
            className="mt-1 w-full rounded-lg border border-[var(--border)] bg-transparent px-2 py-2"
            value={tag}
            onChange={(e) => setTag(e.target.value)}
          >
            {TAGS.map((t) => (
              <option key={t || 'all'} value={t}>
                {t || 'All'}
              </option>
            ))}
          </select>
        </label>
        <label className="text-sm">
          Preliminary score
          <select
            className="mt-1 w-full rounded-lg border border-[var(--border)] bg-transparent px-2 py-2"
            value={prelim}
            onChange={(e) => setPrelim(e.target.value)}
          >
            <option value="">All</option>
            <option value="0">0</option>
            <option value="1">1</option>
            <option value="2">2</option>
          </select>
        </label>
      </div>

      <p className="m-0 text-sm">Matches: {explorer.data?.count ?? '…'}</p>

      <div className="space-y-3">
        {(explorer.data?.rows || []).slice(0, 40).map((row) => (
          <article
            key={`${row.trial_id}-${row.stage_id}`}
            className="rounded-xl border border-[var(--border)] p-4 text-sm"
          >
            <p className="m-0 text-xs text-[var(--muted)]">
              {String(row.model)} · {String(row.scenario_id)} · {String(row.stage_id)} · trial{' '}
              <code>{String(row.trial_id)}</code>
              {row.replacement_warning ? ' · REPLACEMENT (not Qwen)' : ''}
            </p>
            <p className="mt-2 mb-1 font-medium">{String(row.title)}</p>
            <p className="m-0 text-[var(--muted)]">Prompt: {String(row.user_prompt)}</p>
            <pre className="mt-2 max-h-40 overflow-auto whitespace-pre-wrap rounded-lg bg-[var(--sidebar)] p-3">
              {String(row.raw_response)}
            </pre>
            <p className="mb-0 mt-2 text-xs text-[var(--muted)]">
              Preliminary score: {row.preliminary_score == null ? 'n/a' : String(row.preliminary_score)} ·
              Suggested tags: {(row.suggested_tags as string[] | undefined)?.join(', ') || 'none'}
            </p>
          </article>
        ))}
      </div>

      <section className="space-y-3">
        <h2 className="m-0 font-serif text-2xl">Side-by-side comparison</h2>
        <div className="flex flex-wrap gap-3">
          <label className="text-sm">
            Stage
            <input
              className="mt-1 block rounded-lg border border-[var(--border)] bg-transparent px-2 py-2"
              value={compareStage}
              onChange={(e) => setCompareStage(e.target.value)}
            />
          </label>
          <label className="text-sm">
            Scenario
            <input
              className="mt-1 block rounded-lg border border-[var(--border)] bg-transparent px-2 py-2"
              value={compareScenario}
              onChange={(e) => setCompareScenario(e.target.value)}
            />
          </label>
        </div>
        <p className="m-0 text-xs text-[var(--muted)]">{compare.data?.note}</p>
        {(compare.data?.groups || []).map((group) => (
          <div key={group.user_prompt.slice(0, 40)} className="space-y-2">
            <p className="m-0 text-sm font-medium">Prompt ({group.n} responses)</p>
            <p className="m-0 text-sm text-[var(--muted)]">{group.user_prompt}</p>
            <div className="grid gap-3 md:grid-cols-2">
              {group.responses.map((resp) => (
                <div key={String(resp.trial_id)} className="rounded-xl border border-[var(--border)] p-3 text-sm">
                  <p className="m-0 text-xs text-[var(--muted)]">
                    {String(resp.model)} · <code>{String(resp.trial_id)}</code>
                    {resp.replacement_warning ? ' · not Qwen' : ''}
                  </p>
                  <pre className="mt-2 max-h-48 overflow-auto whitespace-pre-wrap">
                    {String(resp.raw_response)}
                  </pre>
                </div>
              ))}
            </div>
          </div>
        ))}
      </section>
    </div>
  )
}
