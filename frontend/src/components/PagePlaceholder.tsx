type PagePlaceholderProps = {
  title: string
  description: string
  statusNote?: string
}

/** Empty research surface — never invents activity metrics. */
export function PagePlaceholder({
  title,
  description,
  statusNote = 'No persisted research data for this view yet.',
}: PagePlaceholderProps) {
  return (
    <div className="mx-auto max-w-3xl space-y-4">
      <header className="space-y-2">
        <h1 className="m-0 text-3xl font-normal tracking-tight">{title}</h1>
        <p className="m-0 text-[var(--muted)] leading-relaxed">{description}</p>
      </header>
      <div
        className="rounded-md border border-dashed border-[var(--border)] bg-[var(--card)] px-4 py-8 text-sm text-[var(--muted)]"
        role="status"
      >
        {statusNote}
      </div>
    </div>
  )
}
