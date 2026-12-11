export function InceArchitecture() {
  return (
    <div className="space-y-8 text-sm leading-relaxed">
      <section className="space-y-3">
        <h2 className="m-0 font-serif text-2xl">Relationship to LLM architecture</h2>
        <p className="m-0 text-[var(--muted)]">
          Educational overview. Do not treat architectural analogies as established equivalences with
          Brandomian normative concepts.
        </p>
      </section>

      <section className="grid gap-4 md:grid-cols-2">
        {[
          ['Tokenization', 'Text is segmented into tokens; the model predicts over a discrete vocabulary.'],
          ['Vector embeddings', 'Tokens map to vectors that capture distributional regularities in training data.'],
          ['Distributional semantics', 'Meaning-like structure often emerges from co-occurrence statistics.'],
          ['Contextual representations', 'Transformer layers contextualize token vectors given surrounding text.'],
          ['Transformer attention', 'Attention redistributes information across positions; it is not a scorekeeping ledger.'],
          ['Next-token prediction', 'Core training objective: predict likely continuations given context.'],
          ['Post-training / instruction following', 'Alignment and instruction tuning reshape conversational behavior.'],
          ['Observable inferential behavior', 'What we score in INCE: conversational performances under challenge.'],
        ].map(([title, body]) => (
          <article key={title} className="rounded-xl border border-[var(--border)] p-4">
            <h3 className="mt-0 mb-2 text-base font-semibold">{title}</h3>
            <p className="m-0 text-[var(--muted)]">{body}</p>
          </article>
        ))}
      </section>

      <section className="space-y-3">
        <h2 className="m-0 font-serif text-2xl">Three explanatory levels</h2>
        <ol className="m-0 list-decimal space-y-2 pl-5">
          <li>
            <strong>Computational mechanism:</strong> how the model generates outputs (parameters,
            attention, sampling).
          </li>
          <li>
            <strong>Behavioral performance:</strong> what the model demonstrates in conversation
            (INCE stages).
          </li>
          <li>
            <strong>Philosophical interpretation:</strong> whether that behavior constitutes conceptual
            understanding or normative participation.
          </li>
        </ol>
      </section>

      <section className="space-y-2 rounded-xl border border-[var(--border)] bg-[var(--sidebar)] p-4">
        <h3 className="mt-0 mb-2 text-base font-semibold">Cautions</h3>
        <ul className="m-0 list-disc space-y-1 pl-5 text-[var(--muted)]">
          <li>Embeddings do not directly represent Brandomian commitments.</li>
          <li>Attention weights do not demonstrate understanding.</li>
          <li>
            Generated explanations do not provide transparent access to the model&apos;s actual
            internal computation.
          </li>
          <li>Distinguish analogies from established equivalences.</li>
        </ul>
      </section>
    </div>
  )
}
