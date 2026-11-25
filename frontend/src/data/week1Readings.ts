export type Reading = {
  id: string
  authors: string
  title: string
  detail: string
  url?: string
  description: string
}

/** Catalog metadata only — no invented quotations or page claims. */
export const WEEK1_READINGS: Reading[] = [
  {
    id: 'lycan-intro',
    authors: 'William G. Lycan',
    title: 'Philosophy of Language: A Contemporary Introduction',
    detail: 'Introduction: Meaning and Reference',
    description:
      'Introductory survey of meaning and reference. Use your own notes for interpretations; do not treat app text as a substitute for the reading.',
  },
  {
    id: 'milliere-buckner-1-2',
    authors: 'Raphaël Millière and Cameron Buckner',
    title: 'A Philosophical Introduction to Language Models, Part I',
    detail: 'Sections 1–2 — Continuity With Classic Debates',
    url: 'https://arxiv.org/pdf/2401.03910',
    description:
      'Frames language models against classic philosophy-of-language debates. Short orientation only; detailed claims belong in your notebook.',
  },
  {
    id: 'alammar-word2vec',
    authors: 'Jay Alammar',
    title: 'The Illustrated Word2Vec',
    detail: 'Interactive visual explanation of static word embeddings',
    url: 'https://jalammar.github.io/illustrated-word2vec/',
    description:
      'Explains distributional static embeddings (one vector per vocabulary word, independent of sentence context).',
  },
  {
    id: 'alammar-transformer',
    authors: 'Jay Alammar',
    title: 'The Illustrated Transformer',
    detail: 'Visual walkthrough of the Transformer architecture',
    url: 'https://jalammar.github.io/illustrated-transformer/',
    description:
      'Explains contextualization via attention — background for BERT-style representations used in Experiment 01.',
  },
]

export const WEEK1_KEY_CONCEPTS = [
  'Meaning',
  'Reference',
  'Distributional semantics',
  'Static embeddings',
  'Contextual representations',
  'Word sense',
  'Linguistic competence vs understanding',
]

export const WEEK1_EXPERIMENT = {
  title: 'Experiment 01 — Static vs. Contextual Representations of Word Meaning',
  researchQuestion:
    'Do contextual Transformer representations distinguish different senses of an ambiguous word more systematically than static word embeddings?',
  hypothesis:
    'For BERT, representations of a target word used with the same intended sense will exhibit greater average cosine similarity than representations of that word used with different intended senses. Define Δ = Mean Within-Sense Similarity − Mean Between-Sense Similarity. Expected under the hypothesis: Δ > 0. This is a hypothesis to test, not a guaranteed result.',
  philosophicalNote:
    'Showing that embeddings encode word-sense information is not equivalent to proving that a model possesses genuine understanding or establishes reference.',
}
