export type DeviceInfo = {
  torch_available: boolean
  preferred: string
  devices: {
    cpu: boolean
    cuda: boolean
    mps: boolean
  }
  cuda_device_count?: number
  torch_version?: string
  detail: string
}

export type LlmInfo = {
  configured: boolean
  base_url: string
  model: string
  api_key_set: boolean
}

export type HealthResponse = {
  status: string
  app: string
  version: string
  device: DeviceInfo
  llm?: LlmInfo
}

export type LlmConfigPublic = {
  configured: boolean
  base_url: string
  model: string
  api_key_set: boolean
  api_key_preview: string
}

export type LlmProbeResult = {
  ok: boolean
  status: string
  detail: string
  http_status?: number
  model?: string | null
}
