import { useEffect, useState } from 'react'
import { useOutletContext } from 'react-router-dom'
import { Field, Panel, btnGhost, textareaClass } from '../../components/ui/Panel'

type Ctx = { week: number }

type AnalysisState = {
  observations: string
  interpretation: string
  alternatives: string
  limits: string
  changes: string
  future: string
}

const empty: AnalysisState = {
  observations: '',
  interpretation: '',
  alternatives: '',
  limits: '',
  changes: '',
  future: '',
}

export function WeekAnalysis() {
  const { week } = useOutletContext<Ctx>()
  const key = `lml-week-${week}-analysis`
  const [state, setState] = useState<AnalysisState>(empty)

  useEffect(() => {
    const raw = localStorage.getItem(key)
    setState(raw ? (JSON.parse(raw) as AnalysisState) : empty)
  }, [key])

  const save = () => {
    localStorage.setItem(key, JSON.stringify(state))
  }

  return (
    <Panel
      title="Philosophical analysis"
      action={
        <button type="button" className={btnGhost} onClick={save}>
          Save analysis
        </button>
      }
    >
      <p className="mt-0 mb-4 text-sm text-[var(--muted)]">
        Separate observations from interpretations. Do not treat a positive Δ as
        proof of understanding or reference.
      </p>
      <div className="grid gap-4">
        {(
          [
            ['observations', 'Observations (what the run showed)'],
            ['interpretation', 'Interpretation'],
            ['alternatives', 'Alternative explanations'],
            ['limits', 'Limits of inference'],
            ['changes', 'Changes in my understanding'],
            ['future', 'Future research'],
          ] as const
        ).map(([field, label]) => (
          <Field key={field} label={label}>
            <textarea
              className={textareaClass}
              value={state[field]}
              onChange={(e) => setState({ ...state, [field]: e.target.value })}
              placeholder={
                field === 'observations'
                  ? 'Leave blank until a real run exists — do not invent numbers.'
                  : undefined
              }
            />
          </Field>
        ))}
      </div>
    </Panel>
  )
}
