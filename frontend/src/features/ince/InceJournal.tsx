import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useState } from 'react'
import { createJournalEntry, fetchJournal } from '../../services/inceApi'

const CATEGORIES = [
  'initial_hypotheses',
  'experimental_planning',
  'observations',
  'failed_approaches',
  'unexpected_findings',
  'methodology_changes',
  'revised_hypotheses',
  'philosophical_objections',
  'reflections_on_learning',
  'professor_feedback_questions',
]

export function InceJournal() {
  const queryClient = useQueryClient()
  const journal = useQuery({ queryKey: ['ince-journal'], queryFn: fetchJournal })
  const [title, setTitle] = useState('')
  const [body, setBody] = useState('')
  const [category, setCategory] = useState('observations')

  const createMut = useMutation({
    mutationFn: () => createJournalEntry({ title, body, category }),
    onSuccess: () => {
      setTitle('')
      setBody('')
      queryClient.invalidateQueries({ queryKey: ['ince-journal'] })
    },
  })

  return (
    <div className="space-y-6">
      <p className="m-0 text-sm text-[var(--muted)]">
        This journal supports evidence of intellectual process. Entries are yours — the software will
        not fabricate personal reflections or portfolio self-assessments.
      </p>

      <form
        className="space-y-3 rounded-xl border border-[var(--border)] p-4"
        onSubmit={(e) => {
          e.preventDefault()
          createMut.mutate()
        }}
      >
        <label className="block text-sm">
          Title
          <input
            className="mt-1 w-full rounded-lg border border-[var(--border)] bg-transparent px-3 py-2"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            required
          />
        </label>
        <label className="block text-sm">
          Category
          <select
            className="mt-1 w-full rounded-lg border border-[var(--border)] bg-transparent px-3 py-2"
            value={category}
            onChange={(e) => setCategory(e.target.value)}
          >
            {CATEGORIES.map((c) => (
              <option key={c} value={c}>
                {c}
              </option>
            ))}
          </select>
        </label>
        <label className="block text-sm">
          Entry
          <textarea
            className="mt-1 w-full rounded-lg border border-[var(--border)] bg-transparent px-3 py-2"
            rows={6}
            value={body}
            onChange={(e) => setBody(e.target.value)}
            required
          />
        </label>
        <button
          type="submit"
          className="rounded-full bg-[var(--accent)] px-4 py-2 text-sm text-[var(--on-accent)]"
          disabled={createMut.isPending}
        >
          Save entry
        </button>
      </form>

      <div className="space-y-3">
        {(journal.data || [])
          .slice()
          .reverse()
          .map((entry) => (
            <article key={String(entry.id)} className="rounded-xl border border-[var(--border)] p-4">
              <p className="m-0 text-xs text-[var(--muted)]">
                {String(entry.category)} · {String(entry.created_at)}
                {entry.updated_at && entry.updated_at !== entry.created_at
                  ? ` · revised ${String(entry.updated_at)}`
                  : ''}
              </p>
              <h3 className="mt-1 mb-2 text-lg">{String(entry.title)}</h3>
              <pre className="m-0 whitespace-pre-wrap font-sans text-sm">{String(entry.body)}</pre>
              {Array.isArray(entry.revisions) && entry.revisions.length > 0 ? (
                <p className="mb-0 mt-2 text-xs text-[var(--muted)]">
                  {entry.revisions.length} revision(s) retained
                </p>
              ) : null}
            </article>
          ))}
      </div>
    </div>
  )
}
