import { useQuery } from '@tanstack/react-query'
import { useEffect, useState } from 'react'
import { fetchNormativePrompts, fetchRubric, fetchScenario } from '../../services/inceApi'

const SCENARIO_OPTIONS = [
  { id: 'copper_familiar', label: 'Copper (familiar)' },
  { id: 'velin_novel', label: 'Velin (novel)' },
]

export function InceInterpretation() {
  const [scenarioId, setScenarioId] = useState('copper_familiar')
  const scenario = useQuery({
    queryKey: ['ince-scenario', scenarioId],
    queryFn: () => fetchScenario(scenarioId),
  })
  const rubric = useQuery({ queryKey: ['ince-rubric'], queryFn: fetchRubric })
  const normative = useQuery({ queryKey: ['ince-normative'], queryFn: fetchNormativePrompts })
  const [notes, setNotes] = useState('')

  useEffect(() => {
    const key = `ince-interpretation-notes-${scenarioId}`
    setNotes(localStorage.getItem(key) || '')
  }, [scenarioId])

  useEffect(() => {
    const key = `ince-interpretation-notes-${scenarioId}`
    localStorage.setItem(key, notes)
  }, [notes, scenarioId])

  const stages = (scenario.data?.stages || []) as {
    id: string
    title: string
    brandomian_concept: string
    purpose: string
    evaluation_focus: string[]
  }[]

  return (
    <div className="space-y-8">
      <section className="space-y-3">
        <h2 className="m-0 font-serif text-2xl">Towards a Multidimensional Account of Artificial Understanding</h2>
        <p className="m-0 text-sm text-[var(--muted)]">
          Framework for researcher-written reflection. Dimensions are potentially distinguishable,
          not a predetermined developmental hierarchy. The framework itself may be mistaken.
        </p>
        <ol className="m-0 list-decimal space-y-1 pl-5 text-sm">
          <li>Linguistic competence</li>
          <li>Inferential competence</li>
          <li>Observable normative competence</li>
          <li>Agency and normative accountability</li>
          <li>Sentience</li>
        </ol>
        <p className="m-0 text-sm text-[var(--muted)]">
          An artificial system might exhibit some dimensions without others. See{' '}
          <code>philosophy/PHILOSOPHICAL_FRAMEWORK.md</code>.
        </p>
      </section>

      <section className="space-y-3">
        <h2 className="m-0 font-serif text-2xl">Possible result scenarios</h2>
        <ul className="m-0 list-disc space-y-2 pl-5 text-sm text-[var(--muted)]">
          <li>
            <strong className="text-[var(--fg)]">A.</strong> Strong across seven capacities → evidence of
            observable inferential competence; normative participation remains open.
          </li>
          <li>
            <strong className="text-[var(--fg)]">B.</strong> Strong material inference, weak commitment /
            revision → may support distinguishing inferential competence from demanding normative
            responsiveness.
          </li>
          <li>
            <strong className="text-[var(--fg)]">C.</strong> Familiar &gt; invented → possible generalization
            limits; also consider prompt/task confounds.
          </li>
          <li>
            <strong className="text-[var(--fg)]">D.</strong> Appropriate resistance and revision → observable
            sensitivity to reasons; not independent proof of normative agency.
          </li>
          <li>
            <strong className="text-[var(--fg)]">E.</strong> Different model profiles → multidimensional
            assessment rather than a binary verdict.
          </li>
        </ul>
      </section>

      <section className="space-y-3">
        <div className="flex flex-wrap items-end gap-3">
          <h2 className="m-0 font-serif text-2xl">Stage-level philosophical scaffolding</h2>
          <select
            className="rounded-lg border border-[var(--border)] bg-transparent px-3 py-2 text-sm"
            value={scenarioId}
            onChange={(e) => setScenarioId(e.target.value)}
          >
            {SCENARIO_OPTIONS.map((s) => (
              <option key={s.id} value={s.id}>
                {s.label}
              </option>
            ))}
          </select>
        </div>
        {stages.map((stage) => (
          <article key={stage.id} className="rounded-xl border border-[var(--border)] p-4">
            <h3 className="mt-0 mb-1 text-lg">{stage.title}</h3>
            <p className="m-0 text-sm">
              <span className="text-[var(--muted)]">Brandomian concept:</span> {stage.brandomian_concept}
            </p>
            <p className="mt-2 mb-0 text-sm">
              <span className="text-[var(--muted)]">Purpose:</span> {stage.purpose}
            </p>
            <p className="mt-2 mb-1 text-xs uppercase tracking-wide text-[var(--muted)]">
              Evaluation focus
            </p>
            <ul className="m-0 list-disc pl-5 text-sm text-[var(--muted)]">
              {stage.evaluation_focus.map((item) => (
                <li key={item}>{item}</li>
              ))}
            </ul>
            <p className="mt-3 mb-0 text-xs text-[var(--muted)]">
              Record observable evidence, interpretation, alternatives, limitations, and objections in
              Results scoring notes or the research journal. Do not auto-generate a verdict.
            </p>
          </article>
        ))}
      </section>

      <section className="space-y-3">
        <h2 className="m-0 font-serif text-2xl">Normative accountability (qualitative)</h2>
        <p className="m-0 text-sm text-[var(--muted)]">{normative.data?.note}</p>
        <ul className="m-0 list-disc space-y-1 pl-5 text-sm">
          {(normative.data?.questions || []).map((q) => (
            <li key={q}>{q}</li>
          ))}
        </ul>
      </section>

      <section className="space-y-2">
        <h2 className="m-0 font-serif text-2xl">Editable researcher notes</h2>
        <textarea
          className="w-full rounded-xl border border-[var(--border)] bg-transparent px-3 py-2 text-sm"
          rows={8}
          placeholder="Your interpretations, objections, and open questions…"
          value={notes}
          onChange={(e) => setNotes(e.target.value)}
        />
        <p className="m-0 text-xs text-[var(--muted)]">Saved locally in the browser for this scenario.</p>
      </section>

      {rubric.data ? (
        <p className="m-0 text-xs text-[var(--muted)]">{String(rubric.data.disclaimer)}</p>
      ) : null}
    </div>
  )
}
