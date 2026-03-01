import request, { type PaginatedResponse } from './request'

// Types
export interface Alert {
  id: number
  title: string
  message: string
  alert_type: string
  alert_level: string
  status: string
  farm_id: number | null
  device_id: number | null
  trigger_value: number | null
  threshold_value: number | null
  user_id: number
  triggered_at: string
  acknowledged_at: string | null
  resolved_at: string | null
  notes: string | null
}

export interface AlertWithDetails extends Alert {
  farm_name: string | null
  device_name: string | null
}

export interface AlertStats {
  total: number
  active: number
  by_level: Record<string, number>
  by_type: Record<string, number>
}

export interface AlertThreshold {
  id: number
  name: string
  farm_id: number
  alert_type: string
  min_value: number | null
  max_value: number | null
  unit: string | null
  notify_email: number
  notify_sms: number
  notify_wechat: number
  is_active: number
  created_at: string
  updated_at: string
}

export interface AlertThresholdCreate {
  name: string
  farm_id: number
  alert_type: string
  min_value?: number
  max_value?: number
  unit?: string
  notify_email?: number
  notify_sms?: number
  notify_wechat?: number
}

export interface AlertThresholdUpdate {
  name?: string
  min_value?: number
  max_value?: number
  unit?: string
  notify_email?: number
  notify_sms?: number
  notify_wechat?: number
  is_active?: number
}

// Alert level labels
export const alertLevelLabels: Record<string, string> = {
  info: '信息',
  warning: '警告',
  error: '错误',
  critical: '严重',
}

// Alert status labels
export const alertStatusLabels: Record<string, string> = {
  active: '活动中',
  acknowledged: '已确认',
  resolved: '已解决',
  dismissed: '已忽略',
}

// Alert type labels
export const alertTypeLabels: Record<string, string> = {
  temperature_high: '温度过高',
  temperature_low: '温度过低',
  humidity_high: '湿度过高',
  humidity_low: '湿度过低',
  soil_moisture_low: '土壤湿度过低',
  soil_ph_abnormal: '土壤PH异常',
  device_offline: '设备离线',
  device_fault: '设备故障',
  power_low: '电量低',
  custom: '自定义',
}

// API functions
export const alertApi = {
  // Get alerts list
  getAlerts(params?: {
    skip?: number
    limit?: number
    farm_id?: number
    level?: string
    status?: string
  }): Promise<PaginatedResponse<Alert>> {
    return request.get('/alerts', { params })
  },

  // Get alert statistics
  getAlertStats(): Promise<AlertStats> {
    return request.get('/alerts/stats')
  },

  // Get alert by id
  getAlert(id: number): Promise<AlertWithDetails> {
    return request.get(`/alerts/${id}`)
  },

  // Acknowledge alert
  acknowledgeAlert(id: number): Promise<Alert> {
    return request.put(`/alerts/${id}/acknowledge`)
  },

  // Resolve alert
  resolveAlert(id: number): Promise<Alert> {
    return request.put(`/alerts/${id}/resolve`)
  },

  // Get thresholds
  getThresholds(params?: {
    skip?: number
    limit?: number
    farm_id?: number
  }): Promise<PaginatedResponse<AlertThreshold>> {
    return request.get('/alerts/thresholds', { params })
  },

  // Create threshold
  createThreshold(data: AlertThresholdCreate): Promise<AlertThreshold> {
    return request.post('/alerts/thresholds', data)
  },

  // Update threshold
  updateThreshold(id: number, data: AlertThresholdUpdate): Promise<AlertThreshold> {
    return request.put(`/alerts/thresholds/${id}`, data)
  },

  // Delete threshold
  deleteThreshold(id: number): Promise<{ message: string }> {
    return request.delete(`/alerts/thresholds/${id}`)
  },
}
