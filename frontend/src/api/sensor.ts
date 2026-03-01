import request, { type PaginatedResponse } from './request'

// Types
export interface SensorData {
  id: number
  device_id: number
  farm_id: number
  recorded_at: string
  temperature: number | null
  humidity: number | null
  soil_moisture: number | null
  soil_ph: number | null
  light_intensity: number | null
  co2: number | null
  wind_speed: number | null
  rainfall: number | null
  battery_level: number | null
  signal_strength: number | null
}

export interface RealtimeSensorData {
  device_id: number
  device_name: string
  device_type: string
  farm_id: number
  farm_name: string
  temperature: number | null
  humidity: number | null
  soil_moisture: number | null
  soil_ph: number | null
  light_intensity: number | null
  co2: number | null
  wind_speed: number | null
  rainfall: number | null
  recorded_at: string
  device_status: string
}

export interface SensorDataStats {
  avg_temperature: number | null
  avg_humidity: number | null
  avg_soil_moisture: number | null
  max_temperature: number | null
  min_temperature: number | null
  max_humidity: number | null
  min_humidity: number | null
}

export interface TimeSeriesPoint {
  time: string
  value: number | null
}

export interface TimeSeriesResponse {
  metric: string
  unit: string | null
  data: TimeSeriesPoint[]
}

// API functions
export const sensorApi = {
  // Get realtime data
  getRealtimeData(farmId?: number): Promise<RealtimeSensorData[]> {
    return request.get('/sensor-data/realtime', { params: { farm_id: farmId } })
  },

  // Get history data
  getHistoryData(params?: {
    device_id?: number
    farm_id?: number
    start_time?: string
    end_time?: string
    skip?: number
    limit?: number
  }): Promise<PaginatedResponse<SensorData>> {
    return request.get('/sensor-data/history', { params })
  },

  // Get timeseries data for charts
  getTimeseries(
    deviceId: number,
    metric: string,
    startTime?: string,
    endTime?: string
  ): Promise<TimeSeriesResponse> {
    return request.get('/sensor-data/timeseries', {
      params: {
        device_id: deviceId,
        metric,
        start_time: startTime,
        end_time: endTime,
      },
    })
  },

  // Get sensor statistics
  getStats(farmId: number, startTime?: string, endTime?: string): Promise<SensorDataStats> {
    return request.get('/sensor-data/stats', {
      params: {
        farm_id: farmId,
        start_time: startTime,
        end_time: endTime,
      },
    })
  },
}
