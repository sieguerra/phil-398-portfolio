const API_BASE = import.meta.env.VITE_API_BASE ?? 'http://127.0.0.1:8000/api'

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: { 'Content-Type': 'application/json', ...(init?.headers || {}) },
    ...init,
  })
  if (!response.ok) {
    let detail = response.statusText
    try {
      const body = await response.json()
      detail = body.detail || JSON.stringify(body)
    } catch {
      /* ignore */
    }
    throw new Error(detail)
  }
  return response.json() as Promise<T>
}

export type InceOverview = {
  title: string
  experiment_name: string
  research_question: string
  distinctions: string[]
  neutrality_note: string
  default_configuration: Record<string, number>
  status: { experiment_count: number; latest: Record<string, unknown> | null }
  methodological_limitations: string[]
}

export type ScenarioSummary = {
  id: string
  condition: string
  label: string
  description: string
  concept_term: string
  stage_count: number
}

export function fetchInceOverview() {
  return request<InceOverview>('/ince/overview')
}

export function fetchScenarios() {
  return request<ScenarioSummary[]>('/ince/scenarios')
}

export function fetchScenario(id: string) {
  return request<Record<string, unknown>>(`/ince/scenarios/${id}`)
}

export function fetchScenarioNetwork(id: string) {
  return request<{
    scenario_id: string
    source: string
    network: {
      nodes: { id: string; label: string; kind: string }[]
      edges: { from: string; to: string; relation: string; note: string }[]
    }
  }>(`/ince/scenarios/${id}/network`)
}

export function fetchProviders() {
  return request<{
    providers: { id: string; label: string; kind: string; notes: string }[]
    configured_slots: {
      provider_id: string
      label: string
      model: string
      base_url: string
      api_key_set: boolean
    }[]
  }>('/ince/providers')
}

export function fetchExperiments() {
  return request<Record<string, unknown>[]>('/ince/experiments')
}

export function fetchExperiment(id: string) {
  return request<{ experiment: Record<string, unknown>; trials: Record<string, unknown>[] }>(
    `/ince/experiments/${id}`,
  )
}

export function fetchTrial(experimentId: string, trialId: string, blind = false) {
  const q = blind ? '?blind=true' : ''
  return request<{
    trial: Record<string, unknown>
    evaluation: Record<string, unknown> | null
    commitments: Record<string, unknown> | null
    blind?: boolean
  }>(`/ince/experiments/${experimentId}/trials/${trialId}${q}`)
}

export function createExperiment(body: Record<string, unknown>) {
  return request<Record<string, unknown>>('/ince/experiments', {
    method: 'POST',
    body: JSON.stringify(body),
  })
}

export function runExperimentSync(experimentId: string) {
  return request<Record<string, unknown>>(`/ince/experiments/${experimentId}/run-sync`, {
    method: 'POST',
  })
}

export function saveEvaluation(
  experimentId: string,
  trialId: string,
  body: Record<string, unknown>,
) {
  return request(`/ince/experiments/${experimentId}/trials/${trialId}/evaluation`, {
    method: 'PUT',
    body: JSON.stringify(body),
  })
}

export function suggestScores(experimentId: string, trialId: string) {
  return request(`/ince/experiments/${experimentId}/trials/${trialId}/ai-suggest`, {
    method: 'POST',
  })
}

export function saveCommitments(
  experimentId: string,
  trialId: string,
  entries: Record<string, unknown>[],
) {
  return request(`/ince/experiments/${experimentId}/trials/${trialId}/commitments`, {
    method: 'PUT',
    body: JSON.stringify({ entries }),
  })
}

export function exportExperiment(experimentId: string) {
  return request<{ export_dir: string; files: string[] }>(
    `/ince/experiments/${experimentId}/export`,
    { method: 'POST' },
  )
}

export function fetchResultsSummary() {
  return request<Record<string, unknown>>('/ince/results/summary')
}

export function fetchRubric() {
  return request<Record<string, unknown>>('/ince/rubric')
}

export function fetchJournal() {
  return request<Record<string, unknown>[]>('/ince/journal')
}

export function createJournalEntry(body: {
  title: string
  body: string
  category: string
  tags?: string[]
}) {
  return request('/ince/journal', { method: 'POST', body: JSON.stringify(body) })
}

export function fetchNormativePrompts() {
  return request<{ questions: string[]; note: string }>('/ince/philosophy/normative-prompts')
}

export function saveResearcherEvaluation(
  experimentId: string,
  trialId: string,
  body: Record<string, unknown>,
) {
  return request(`/ince/experiments/${experimentId}/trials/${trialId}/researcher-evaluation`, {
    method: 'PUT',
    body: JSON.stringify(body),
  })
}

export function revealTrial(experimentId: string, trialId: string) {
  return request<Record<string, unknown>>(
    `/ince/experiments/${experimentId}/trials/${trialId}/reveal`,
  )
}

export function fetchAudit(includeSynthetic = false) {
  return request<Record<string, unknown>>(
    `/ince/audit?include_synthetic=${includeSynthetic ? 'true' : 'false'}`,
  )
}

export function fetchStageAnalysis() {
  return request<Record<string, unknown>>('/ince/analysis/stages')
}

export function fetchExplorer(params: Record<string, string | number | undefined>) {
  const qs = new URLSearchParams()
  Object.entries(params).forEach(([k, v]) => {
    if (v !== undefined && v !== '') qs.set(k, String(v))
  })
  const q = qs.toString()
  return request<{
    count: number
    tag_definitions: Record<string, string>
    note: string
    rows: Record<string, unknown>[]
  }>(`/ince/explorer${q ? `?${q}` : ''}`)
}

export function fetchCompare(stageId: string, scenarioId?: string) {
  const qs = new URLSearchParams({ stage_id: stageId })
  if (scenarioId) qs.set('scenario_id', scenarioId)
  return request<{
    groups: { user_prompt: string; responses: Record<string, unknown>[]; n: number }[]
    note: string
  }>(`/ince/explorer/compare?${qs}`)
}

export function fetchNotebook() {
  return request<Record<string, unknown>>('/ince/notebook')
}

export function saveNotebookEntry(body: Record<string, unknown>) {
  return request('/ince/notebook/entries', { method: 'POST', body: JSON.stringify(body) })
}

export function saveNotebookSection(sectionId: string, notes: Record<string, string>) {
  return request(`/ince/notebook/sections/${sectionId}`, {
    method: 'PUT',
    body: JSON.stringify({ notes }),
  })
}

export function exportProfessorPacket(maxTranscripts = 6) {
  return request<{ export_dir: string; files: string[]; payload_preview: Record<string, unknown> }>(
    `/ince/export/professor?max_transcripts=${maxTranscripts}`,
    { method: 'POST' },
  )
}

export function fetchFollowupInfo() {
  return request<Record<string, unknown>>('/ince/followup/info')
}
