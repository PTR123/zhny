import request, { type PaginatedResponse } from './request'

// Types
export interface Device {
  id: number
  name: string
  code: string
  description: string | null
  device_type: string
  device_sn: string
  manufacturer: string | null
  model: string | null
  farm_id: number
  location: string | null
  latitude: number | null
  longitude: number | null
  status: string
  mode: string
  is_active: boolean
  current_value: number | null
  min_value: number | null
  max_value: number | null
  unit: string | null
  last_seen: string | null
  created_at: string
  updated_at: string
}

export interface DeviceStats {
  total: number
  online: number
  offline: number
  fault: number
}

export interface DeviceCreate {
  name: string
  code: string
  device_type: string
  device_sn: string
  farm_id: number
  description?: string
  manufacturer?: string
  model?: string
  location?: string
  latitude?: number
  longitude?: number
  min_value?: number
  max_value?: number
  unit?: string
}

export interface DeviceUpdate {
  name?: string
  description?: string
  location?: string
  latitude?: number
  longitude?: number
  mode?: string
  min_value?: number
  max_value?: number
  unit?: string
  is_active?: boolean
}

export interface DeviceControl {
  value?: number
  mode?: string
}

// Device type labels
export const deviceTypeLabels: Record<string, string> = {
  temperature: '温度传感器',
  humidity: '湿度传感器',
  soil_moisture: '土壤湿度传感器',
  soil_ph: '土壤PH传感器',
  light: '光照传感器',
  co2: 'CO2传感器',
  wind_speed: '风速传感器',
  rainfall: '雨量传感器',
  irrigation: '灌溉设备',
  ventilation: '通风设备',
  lighting: '补光设备',
  heating: '加温设备',
  cooling: '降温设备',
  fertilization: '施肥设备',
}

// Device status labels
export const deviceStatusLabels: Record<string, string> = {
  online: '在线',
  offline: '离线',
  fault: '故障',
  maintenance: '维护中',
}

// Device mode labels
export const deviceModeLabels: Record<string, string> = {
  manual: '手动',
  auto: '自动',
  scheduled: '定时',
}

// API functions
export const deviceApi = {
  // Get devices list
  getDevices(params?: {
    skip?: number
    limit?: number
    farm_id?: number
    device_type?: string
    status?: string
  }): Promise<PaginatedResponse<Device>> {
    return request.get('/devices', { params })
  },

  // Get device statistics
  getDeviceStats(farmId?: number): Promise<DeviceStats> {
    return request.get('/devices/stats', { params: { farm_id: farmId } })
  },

  // Get device by id
  getDevice(id: number): Promise<Device> {
    return request.get(`/devices/${id}`)
  },

  // Create device
  createDevice(data: DeviceCreate): Promise<Device> {
    return request.post('/devices', data)
  },

  // Update device
  updateDevice(id: number, data: DeviceUpdate): Promise<Device> {
    return request.put(`/devices/${id}`, data)
  },

  // Control device
  controlDevice(id: number, data: DeviceControl): Promise<Device> {
    return request.post(`/devices/${id}/control`, data)
  },

  // Delete device
  deleteDevice(id: number): Promise<{ message: string }> {
    return request.delete(`/devices/${id}`)
  },
}
