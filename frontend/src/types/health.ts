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

export type HealthResponse = {
  status: string
  app: string
  version: string
  device: DeviceInfo
}
