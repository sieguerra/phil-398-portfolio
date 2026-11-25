import { useMemo, useState } from 'react'
import {
  WEEK1_CHALLENGE_SENTENCES,
  WEEK1_MAIN_SENTENCES,
  validateMainDataset,
  type TestSentence,
} from '../../data/week1Dataset'
import { btnGhost, inputClass } from '../../components/ui/Panel'
import { Download, Search } from 'lucide-react'

const STORAGE_KEY = 'lml-week1-dataset'

function loadRows(): TestSentence[] {
  try {
    const raw = localStorage.getItem(STORAGE_KEY)
    if (raw) return JSON.parse(raw) as TestSentence[]
  } catch {
    /* seed */
  }
  return [...WEEK1_MAIN_SENTENCES, ...WEEK1_CHALLENGE_SENTENCES]
}

export function DatasetTable() {
  const [rows, setRows] = useState<TestSentence[]>(loadRows)
  const [query, setQuery] = useState('')
  const [word, setWord] = useState<'all' | TestSentence['targetWord']>('all')
  const [setFilter, setSetFilter] = useState<'all' | 'main' | 'challenge' | 'pilot'>(
    'main',
  )
  const [editing, setEditing] = useState<TestSentence | null>(null)

  const persist = (next: TestSentence[]) => {
    setRows(next)
    localStorage.setItem(STORAGE_KEY, JSON.stringify(next))
  }

  const filtered = useMemo(() => {
    return rows.filter((r) => {
      if (setFilter !== 'all' && r.dataset !== setFilter) return false
      if (word !== 'all' && r.targetWord !== word) return false
      if (!query.trim()) return true
      const q = query.toLowerCase()
      return (
        r.sentence.toLowerCase().includes(q) ||
        r.id.toLowerCase().includes(q) ||
        r.senseLabel.toLowerCase().includes(q)
      )
    })
  }, [rows, query, word, setFilter])

  const errors = validateMainDataset(rows)
  const mainCount = rows.filter((r) => r.dataset === 'main' && r.included).length

  const exportJson = () => {
    const blob = new Blob([JSON.stringify(rows, null, 2)], {
      type: 'application/json',
    })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = 'week1-dataset.json'
    a.click()
    URL.revokeObjectURL(url)
  }

  const exportCsv = () => {
    const header = ['id', 'targetWord', 'sense', 'senseLabel', 'dataset', 'included', 'sentence']
    const lines = [
      header.join(','),
      ...rows.map((r) =>
        [
          r.id,
          r.targetWord,
          r.sense,
          JSON.stringify(r.senseLabel),
          r.dataset,
          r.included,
          JSON.stringify(r.sentence),
        ].join(','),
      ),
    ]
    const blob = new Blob([lines.join('\n')], { type: 'text/csv' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = 'week1-dataset.csv'
    a.click()
    URL.revokeObjectURL(url)
  }

  const saveEdit = () => {
    if (!editing) return
    persist(rows.map((r) => (r.id === editing.id ? editing : r)))
    setEditing(null)
  }

  return (
    <div className="mx-auto max-w-6xl space-y-4">
      <header className="space-y-2">
        <h1 className="m-0 text-3xl font-normal tracking-tight">Dataset Library</h1>
        <p className="m-0 text-[var(--muted)]">
          Week 1 ambiguous-word sentences. Main set target: 48 included examples.
          Challenge rows stay separate from the primary outcome.
        </p>
      </header>

      <div className="flex flex-wrap items-center gap-3 rounded-lg border border-[var(--border)] bg-[var(--card)] p-3">
        <div className="relative min-w-[12rem] flex-1">
          <Search className="pointer-events-none absolute top-2.5 left-2.5 h-4 w-4 text-[var(--muted)]" />
          <input
            className={`${inputClass} pl-8`}
            placeholder="Search sentences…"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
          />
        </div>
        <select
          className={inputClass}
          style={{ width: 'auto' }}
          value={word}
          onChange={(e) => setWord(e.target.value as typeof word)}
        >
          <option value="all">All words</option>
          <option value="bank">bank</option>
          <option value="bat">bat</option>
          <option value="crane">crane</option>
        </select>
        <select
          className={inputClass}
          style={{ width: 'auto' }}
          value={setFilter}
          onChange={(e) => setSetFilter(e.target.value as typeof setFilter)}
        >
          <option value="all">All sets</option>
          <option value="main">Main</option>
          <option value="challenge">Challenge</option>
          <option value="pilot">Pilot</option>
        </select>
        <button type="button" className={btnGhost} onClick={exportJson}>
          <Download className="h-4 w-4" /> JSON
        </button>
        <button type="button" className={btnGhost} onClick={exportCsv}>
          <Download className="h-4 w-4" /> CSV
        </button>
        <button
          type="button"
          className={btnGhost}
          onClick={() => {
            localStorage.removeItem(STORAGE_KEY)
            setRows(loadRows())
          }}
        >
          Reset seed
        </button>
      </div>

      <div className="flex flex-wrap gap-3 text-sm">
        <span className="rounded-full border border-[var(--border)] px-3 py-1">
          Showing {filtered.length}
        </span>
        <span className="rounded-full border border-[var(--border)] px-3 py-1">
          Main included: {mainCount}/48
        </span>
        {errors.length === 0 ? (
          <span className="rounded-full border border-[var(--ok)] px-3 py-1 text-[var(--ok)]">
            Validation OK
          </span>
        ) : (
          <span className="rounded-full border border-[var(--danger)] px-3 py-1 text-[var(--danger)]">
            {errors.length} validation issue(s)
          </span>
        )}
      </div>

      {errors.length > 0 ? (
        <ul className="m-0 list-disc rounded-md border border-[var(--danger)] bg-[var(--card)] px-6 py-3 text-sm text-[var(--danger)]">
          {errors.map((e) => (
            <li key={e}>{e}</li>
          ))}
        </ul>
      ) : null}

      <div className="overflow-x-auto rounded-lg border border-[var(--border)] bg-[var(--card)]">
        <table className="w-full min-w-[52rem] border-collapse text-left text-sm">
          <thead className="border-b border-[var(--border)] text-xs tracking-wide text-[var(--muted)] uppercase">
            <tr>
              <th className="px-3 py-2 font-medium">ID</th>
              <th className="px-3 py-2 font-medium">Word</th>
              <th className="px-3 py-2 font-medium">Sense</th>
              <th className="px-3 py-2 font-medium">Set</th>
              <th className="px-3 py-2 font-medium">Sentence</th>
              <th className="px-3 py-2 font-medium"> </th>
            </tr>
          </thead>
          <tbody>
            {filtered.map((row) => (
              <tr key={row.id} className="border-b border-[var(--border)] align-top">
                <td className="px-3 py-2 font-mono text-xs text-[var(--muted)]">
                  {row.id}
                </td>
                <td className="px-3 py-2">{row.targetWord}</td>
                <td className="px-3 py-2 text-[var(--muted)]">{row.senseLabel}</td>
                <td className="px-3 py-2">{row.dataset}</td>
                <td className="px-3 py-2 leading-relaxed">{row.sentence}</td>
                <td className="px-3 py-2">
                  <button
                    type="button"
                    className="text-[var(--accent)]"
                    onClick={() => setEditing(row)}
                  >
                    Edit
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {editing ? (
        <div
          className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4"
          role="dialog"
          aria-modal
          aria-label="Edit sentence"
        >
          <div className="w-full max-w-lg space-y-3 rounded-lg border border-[var(--border)] bg-[var(--card)] p-4 shadow-lg">
            <h2 className="m-0 text-lg font-medium">Edit {editing.id}</h2>
            <textarea
              className="min-h-[6rem] w-full rounded-md border border-[var(--border)] bg-[var(--bg)] px-3 py-2 text-sm"
              value={editing.sentence}
              onChange={(e) => setEditing({ ...editing, sentence: e.target.value })}
            />
            <input
              className={inputClass}
              value={editing.senseLabel}
              onChange={(e) => setEditing({ ...editing, senseLabel: e.target.value })}
            />
            <label className="flex items-center gap-2 text-sm">
              <input
                type="checkbox"
                checked={editing.included}
                onChange={(e) =>
                  setEditing({ ...editing, included: e.target.checked })
                }
              />
              Included in set
            </label>
            <div className="flex justify-end gap-2">
              <button type="button" className={btnGhost} onClick={() => setEditing(null)}>
                Cancel
              </button>
              <button type="button" className={btnGhost} onClick={saveEdit}>
                Save
              </button>
            </div>
          </div>
        </div>
      ) : null}
    </div>
  )
}
