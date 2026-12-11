import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useEffect, useState } from 'react'
import { fetchNotebook, saveNotebookEntry, saveNotebookSection } from '../../services/inceApi'

const FIELDS = [
  ['raw_observation', 'Raw observation'],
  ['my_interpretation', 'My interpretation'],
  ['brandomian_concept', 'Brandomian concept'],
  ['alternative_explanations', 'Alternative explanations'],
  ['evidence_supporting', 'Evidence supporting the interpretation'],
  ['evidence_challenging', 'Evidence challenging the interpretation'],
  ['relevant_scholarly_position', 'Relevant scholarly position'],
  ['methodological_limitations', 'Methodological limitations'],
  ['revised_hypothesis', 'Revised hypothesis'],
] as const

export function IncePhilNotebook() {
  const queryClient = useQueryClient()
  const notebook = useQuery({ queryKey: ['ince-notebook'], queryFn: fetchNotebook })
  const [entry, setEntry] = useState<Record<string, string>>({})
  const [sectionDrafts, setSectionDrafts] = useState<Record<string, Record<string, string>>>({})

  useEffect(() => {
    const sections = (notebook.data?.sections || []) as {
      id: string
      notes: Record<string, string>
    }[]
    const drafts: Record<string, Record<string, string>> = {}
    for (const section of sections) {
      drafts[section.id] = { ...(section.notes || {}) }
    }
    setSectionDrafts(drafts)
  }, [notebook.dataUpdatedAt])

  const entryMut = useMutation({
    mutationFn: () => saveNotebookEntry(entry),
    onSuccess: () => {
      setEntry({})
      queryClient.invalidateQueries({ queryKey: ['ince-notebook'] })
    },
  })

  const sectionMut = useMutation({
    mutationFn: ({ id, notes }: { id: string; notes: Record<string, string> }) =>
      saveNotebookSection(id, notes),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['ince-notebook'] }),
  })

  return (
    <div className="space-y-8">
      <p className="m-0 text-sm text-[var(--muted)]">
        Structured researcher notebook. Fields are blank for your writing — this UI will not generate
        philosophical conclusions or personal reflections.
      </p>

      <section className="space-y-3 rounded-xl border border-[var(--border)] p-4">
        <h2 className="m-0 font-serif text-2xl">New entry (optional trial link)</h2>
        <div className="grid gap-3 md:grid-cols-3">
          <input
            className="rounded-lg border border-[var(--border)] bg-transparent px-3 py-2 text-sm"
            placeholder="experiment_id"
            value={entry.experiment_id || ''}
            onChange={(e) => setEntry((p) => ({ ...p, experiment_id: e.target.value }))}
          />
          <input
            className="rounded-lg border border-[var(--border)] bg-transparent px-3 py-2 text-sm"
            placeholder="trial_id"
            value={entry.trial_id || ''}
            onChange={(e) => setEntry((p) => ({ ...p, trial_id: e.target.value }))}
          />
          <input
            className="rounded-lg border border-[var(--border)] bg-transparent px-3 py-2 text-sm"
            placeholder="stage_id"
            value={entry.stage_id || ''}
            onChange={(e) => setEntry((p) => ({ ...p, stage_id: e.target.value }))}
          />
        </div>
        {FIELDS.map(([key, label]) => (
          <label key={key} className="block text-sm">
            {label}
            <textarea
              className="mt-1 w-full rounded-lg border border-[var(--border)] bg-transparent px-3 py-2"
              rows={2}
              value={entry[key] || ''}
              onChange={(e) => setEntry((p) => ({ ...p, [key]: e.target.value }))}
            />
          </label>
        ))}
        <button
          type="button"
          className="rounded-full bg-[var(--accent)] px-4 py-2 text-sm text-[var(--on-accent)]"
          onClick={() => entryMut.mutate()}
        >
          Save entry
        </button>
      </section>

      <section className="space-y-4">
        <h2 className="m-0 font-serif text-2xl">Thematic sections</h2>
        {((notebook.data?.sections || []) as {
          id: string
          title: string
          prompt: string
          notes: Record<string, string>
        }[]).map((section) => (
          <article key={section.id} className="rounded-xl border border-[var(--border)] p-4">
            <h3 className="mt-0 mb-1 text-lg">{section.title}</h3>
            <p className="m-0 text-sm text-[var(--muted)]">{section.prompt}</p>
            {FIELDS.map(([key, label]) => (
              <label key={key} className="mt-3 block text-sm">
                {label}
                <textarea
                  className="mt-1 w-full rounded-lg border border-[var(--border)] bg-transparent px-3 py-2"
                  rows={2}
                  value={sectionDrafts[section.id]?.[key] || ''}
                  onChange={(e) =>
                    setSectionDrafts((prev) => ({
                      ...prev,
                      [section.id]: { ...(prev[section.id] || {}), [key]: e.target.value },
                    }))
                  }
                />
              </label>
            ))}
            <button
              type="button"
              className="mt-3 rounded-full border border-[var(--border)] px-4 py-2 text-sm"
              onClick={() =>
                sectionMut.mutate({ id: section.id, notes: sectionDrafts[section.id] || {} })
              }
            >
              Save section
            </button>
          </article>
        ))}
      </section>
    </div>
  )
}
