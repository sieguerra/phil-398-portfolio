import { useEffect, useState } from 'react'
import { useOutletContext } from 'react-router-dom'
import {
  Field,
  Panel,
  btnGhost,
  btnPrimary,
  inputClass,
  textareaClass,
} from '../../components/ui/Panel'
import { WEEK1_EXPERIMENT } from '../../data/week1Readings'
import { setWeek1Status } from '../../lib/researchStatus'

type Ctx = { week: number }

type DesignState = {
  researchQuestion: string
  hypothesis: string
  independentVars: string
  dependentVars: string
  models: string
  methodology: string
  controls: string
  metrics: string
  limitations: string
}

function defaults(week: number): DesignState {
  if (week === 1) {
    return {
      researchQuestion: WEEK1_EXPERIMENT.researchQuestion,
      hypothesis: WEEK1_EXPERIMENT.hypothesis,
      independentVars:
        'Representation type (static Word2Vec vs contextual BERT layer 8); intended sense label',
      dependentVars:
        'Cosine similarity; within-sense mean; between-sense mean; Δ',
      models: 'Word2Vec (text8, gensim); bert-base-uncased (HF), primary layer 8',
      methodology:
        'Extract target-word vectors per sentence; compute unique within- and between-sense pairs per ambiguous word; macro-average Δ across bank/bat/crane.',
      controls:
        'Optional: vocabulary overlap; layer sweep (exploratory); challenge set (separate).',
      metrics: 'Primary: per-word Δ and macro-average Δ. Cosine similarity.',
      limitations:
        'Word2Vec vs BERT does not isolate contextualization causally (architecture, objective, capacity, data differ). Positive Δ ≠ understanding or reference.',
    }
  }
  return {
    researchQuestion: '',
    hypothesis: '',
    independentVars: '',
    dependentVars: '',
    models: '',
    methodology: '',
    controls: '',
    metrics: '',
    limitations: '',
  }
}

function keyFor(week: number) {
  return `lml-week-${week}-design`
}

export function WeekDesign() {
  const { week } = useOutletContext<Ctx>()
  const [design, setDesign] = useState<DesignState>(() => defaults(week))
  const [message, setMessage] = useState<string | null>(null)

  useEffect(() => {
    const raw = localStorage.getItem(keyFor(week))
    setDesign(raw ? (JSON.parse(raw) as DesignState) : defaults(week))
    setMessage(null)
  }, [week])

  const update = <K extends keyof DesignState>(key: K, value: DesignState[K]) => {
    setDesign((d) => ({ ...d, [key]: value }))
  }

  const save = () => {
    localStorage.setItem(keyFor(week), JSON.stringify(design))
    if (week === 1) {
      setWeek1Status('designing')
      window.dispatchEvent(new Event('lml-status'))
    }
    setMessage('Design draft saved locally.')
  }

  return (
    <div className="space-y-4">
      <Panel
        title="Experimental design"
        action={
          <div className="flex flex-wrap gap-2">
            <button type="button" className={btnGhost} onClick={save}>
              Save draft
            </button>
            <button
              type="button"
              className={btnPrimary}
              disabled
              title="Requires freeze API (issue #6)"
            >
              Freeze experimental design
            </button>
          </div>
        }
      >
        <p className="mt-0 mb-4 text-sm text-[var(--muted)]">
          Edit freely while drafting. Freeze (immutable snapshot) lands with the
          study-registration API — button disabled until then.
        </p>
        {message ? (
          <p className="mb-4 text-sm text-[var(--ok)]" role="status">
            {message}
          </p>
        ) : null}
        <div className="grid gap-4">
          <Field label="Research question">
            <textarea
              className={textareaClass}
              value={design.researchQuestion}
              onChange={(e) => update('researchQuestion', e.target.value)}
            />
          </Field>
          <Field label="Hypothesis">
            <textarea
              className={textareaClass}
              value={design.hypothesis}
              onChange={(e) => update('hypothesis', e.target.value)}
            />
          </Field>
          <div className="grid gap-4 md:grid-cols-2">
            <Field label="Independent variables">
              <textarea
                className={textareaClass}
                value={design.independentVars}
                onChange={(e) => update('independentVars', e.target.value)}
              />
            </Field>
            <Field label="Dependent variables">
              <textarea
                className={textareaClass}
                value={design.dependentVars}
                onChange={(e) => update('dependentVars', e.target.value)}
              />
            </Field>
          </div>
          <Field label="Models and datasets">
            <input
              className={inputClass}
              value={design.models}
              onChange={(e) => update('models', e.target.value)}
            />
          </Field>
          <Field label="Methodology">
            <textarea
              className={textareaClass}
              value={design.methodology}
              onChange={(e) => update('methodology', e.target.value)}
            />
          </Field>
          <Field label="Controls">
            <textarea
              className={textareaClass}
              value={design.controls}
              onChange={(e) => update('controls', e.target.value)}
            />
          </Field>
          <Field label="Evaluation metrics">
            <textarea
              className={textareaClass}
              value={design.metrics}
              onChange={(e) => update('metrics', e.target.value)}
            />
          </Field>
          <Field label="Anticipated limitations">
            <textarea
              className={textareaClass}
              value={design.limitations}
              onChange={(e) => update('limitations', e.target.value)}
            />
          </Field>
        </div>
      </Panel>
    </div>
  )
}
