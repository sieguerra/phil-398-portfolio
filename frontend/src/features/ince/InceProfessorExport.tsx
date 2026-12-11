import { useMutation } from '@tanstack/react-query'
import { exportProfessorPacket } from '../../services/inceApi'

export function InceProfessorExport() {
  const mut = useMutation({ mutationFn: () => exportProfessorPacket(6) })

  return (
    <div className="space-y-4">
      <h2 className="m-0 font-serif text-2xl">Professor-facing evidence export</h2>
      <p className="m-0 text-sm text-[var(--muted)]">
        Concise packet with research question, methodology, verified descriptive results, selected
        verbatim transcripts (with trial IDs), limitations, blank interpretation sections, and
        separately exported researcher annotations.
      </p>
      <button
        type="button"
        className="rounded-full bg-[var(--accent)] px-4 py-2 text-sm text-[var(--on-accent)] disabled:opacity-40"
        disabled={mut.isPending}
        onClick={() => mut.mutate()}
      >
        {mut.isPending ? 'Exporting…' : 'Generate professor packet'}
      </button>
      {mut.data ? (
        <div className="rounded-xl border border-[var(--border)] p-4 text-sm">
          <p className="m-0">
            Export dir: <code>{mut.data.export_dir}</code>
          </p>
          <ul className="mt-2 mb-0 list-disc pl-5">
            {mut.data.files.map((f) => (
              <li key={f}>
                <code>{f}</code>
              </li>
            ))}
          </ul>
          <pre className="mt-3 overflow-auto rounded-lg bg-[var(--sidebar)] p-3 text-xs">
            {JSON.stringify(mut.data.payload_preview, null, 2)}
          </pre>
        </div>
      ) : null}
      {mut.isError ? (
        <p className="text-sm text-[var(--danger)]">{(mut.error as Error).message}</p>
      ) : null}
    </div>
  )
}
