import type {
  HealthResponse,
  LlmConfigPublic,
  LlmProbeResult,
} from '../types/health'

export async function fetchHealth(): Promise<HealthResponse> {
  const response = await fetch('/api/health')
  if (!response.ok) {
    throw new Error(`Health check failed (${response.status})`)
  }
  return response.json() as Promise<HealthResponse>
}

export async function fetchLlmConfig(): Promise<LlmConfigPublic> {
  const response = await fetch('/api/llm/config')
  if (!response.ok) {
    throw new Error(`LLM config failed (${response.status})`)
  }
  return response.json() as Promise<LlmConfigPublic>
}

export async function saveLlmConfig(body: {
  base_url: string
  api_key: string
  model: string
}): Promise<LlmConfigPublic> {
  const response = await fetch('/api/llm/config', {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  })
  if (!response.ok) {
    throw new Error(`Saving LLM config failed (${response.status})`)
  }
  return response.json() as Promise<LlmConfigPublic>
}

export async function probeLlm(): Promise<LlmProbeResult> {
  const response = await fetch('/api/llm/probe', { method: 'POST' })
  if (!response.ok) {
    throw new Error(`LLM probe failed (${response.status})`)
  }
  return response.json() as Promise<LlmProbeResult>
}
