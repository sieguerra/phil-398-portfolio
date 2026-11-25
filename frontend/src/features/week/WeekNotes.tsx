import { useEffect, useState } from 'react'
import { useOutletContext } from 'react-router-dom'
import { Field, Panel, btnGhost, textareaClass } from '../../components/ui/Panel'
import { setWeek1Status, type ExperimentStatus } from '../../lib/researchStatus'

type Ctx = { week: number }

type NoteState = {
  motivation: string
  arguments: string
  objections: string
  unresolved: string
}

const empty: NoteState = {
  motivation: '',
  arguments: '',
  objections: '',
  unresolved: '',
}

function keyFor(week: number) {
  return `lml-week-${week}-notes`
}

export function WeekNotes() {
  const { week } = useOutletContext<Ctx>()
  const [notes, setNotes] = useState<NoteState>(empty)
  const [savedAt, setSavedAt] = useState<string | null>(null)

  useEffect(() => {
    try {
      const raw = localStorage.getItem(keyFor(week))
      setNotes(raw ? (JSON.parse(raw) as NoteState) : empty)
      setSavedAt(null)
    } catch {
      setNotes(empty)
    }
  }, [week])

  const save = () => {
    localStorage.setItem(keyFor(week), JSON.stringify(notes))
    setSavedAt(new Date().toLocaleTimeString())
    if (week === 1) {
      setWeek1Status('designing' as ExperimentStatus)
      window.dispatchEvent(new Event('lml-status'))
    }
  }

  return (
    <div className="space-y-4">
      <Panel
        title="Philosophical notes"
        action={
          <button type="button" className={btnGhost} onClick={save}>
            Save notes{savedAt ? ` · ${savedAt}` : ''}
          </button>
        }
      >
        <div className="grid gap-4">
          <Field label="Conceptual explanations / motivation">
            <textarea
              className={textareaClass}
              value={notes.motivation}
              onChange={(e) => setNotes({ ...notes, motivation: e.target.value })}
            />
          </Field>
          <Field
            label="Arguments from the readings"
            hint="Paraphrase carefully. Paste direct quotations only with your own citation."
          >
            <textarea
              className={textareaClass}
              value={notes.arguments}
              onChange={(e) => setNotes({ ...notes, arguments: e.target.value })}
            />
          </Field>
          <Field label="Objections and counterarguments">
            <textarea
              className={textareaClass}
              value={notes.objections}
              onChange={(e) => setNotes({ ...notes, objections: e.target.value })}
            />
          </Field>
          <Field label="Unresolved philosophical questions">
            <textarea
              className={textareaClass}
              value={notes.unresolved}
              onChange={(e) => setNotes({ ...notes, unresolved: e.target.value })}
            />
          </Field>
        </div>
      </Panel>
    </div>
  )
}
