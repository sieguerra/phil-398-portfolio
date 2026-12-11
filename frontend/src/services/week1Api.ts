export type ModelStatusResponse = {
  bert: {
    model_id: string
    primary_layer: number
    ready: boolean
    cache_dir: string
    approx_disk?: string
  }
  word2vec: {
    ready: boolean
    path: string
    params: Record<string, unknown>
    note: string
    approx_disk?: string
  }
  preparation?: {
    status: string
    message: string
    target?: string | null
    error?: string | null
  }
  week1_uses: string
  remote_llm: string
}

export type RunProgress = {
  run_id: string
  status: string
  progress: number
  message: string
  error?: string | null
}

export async function fetchWeek1ModelStatus(): Promise<ModelStatusResponse> {
  const res = await fetch('/api/week1/models/status')
  if (!res.ok) throw new Error(`Model status failed (${res.status})`)
  return res.json()
}

export async function prepareWeek1Models(
  model: 'bert' | 'word2vec' | 'both',
): Promise<unknown> {
  const res = await fetch('/api/week1/models/prepare', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ model }),
  })
  if (!res.ok) {
    const text = await res.text()
    throw new Error(text || `Prepare failed (${res.status})`)
  }
  return res.json()
}

export async function startWeek1Run(bertLayer = 8): Promise<{ run_id: string }> {
  const res = await fetch('/api/week1/runs', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ bert_layer: bertLayer }),
  })
  if (!res.ok) throw new Error(`Start run failed (${res.status})`)
  return res.json()
}

export async function fetchRunProgress(runId: string): Promise<RunProgress> {
  const res = await fetch(`/api/week1/runs/${runId}/progress`)
  if (!res.ok) throw new Error(`Progress failed (${res.status})`)
  return res.json()
}

export async function fetchRun(runId: string): Promise<Record<string, unknown>> {
  const res = await fetch(`/api/week1/runs/${runId}`)
  if (!res.ok) throw new Error(`Run fetch failed (${res.status})`)
  return res.json()
}

export async function listRuns(): Promise<{ runs: Array<Record<string, unknown>> }> {
  const res = await fetch('/api/week1/runs')
  if (!res.ok) throw new Error(`List runs failed (${res.status})`)
  return res.json()
}
