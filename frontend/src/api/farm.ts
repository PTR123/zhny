import request, { type PaginatedResponse } from './request'

// Types
export interface Farm {
  id: number
  name: string
  code: string
  description: string | null
  farm_type: string
  address: string | null
  latitude: number | null
  longitude: number | null
  area: number | null
  owner_id: number
  is_active: number
  created_at: string
  updated_at: string
}

export interface FarmWithDetails extends Farm {
  device_count: number
  crop_count: number
}

export interface FarmCreate {
  name: string
  code: string
  description?: string
  farm_type?: string
  address?: string
  latitude?: number
  longitude?: number
  area?: number
}

export interface FarmUpdate {
  name?: string
  description?: string
  farm_type?: string
  address?: string
  latitude?: number
  longitude?: number
  area?: number
  is_active?: number
}

// API functions
export const farmApi = {
  // Get farms list
  getFarms(params?: {
    skip?: number
    limit?: number
    is_active?: number
  }): Promise<PaginatedResponse<Farm>> {
    return request.get('/farms', { params })
  },

  // Get all farms (for dropdown)
  getAllFarms(): Promise<Farm[]> {
    return request.get('/farms/all')
  },

  // Get farm by id
  getFarm(id: number): Promise<FarmWithDetails> {
    return request.get(`/farms/${id}`)
  },

  // Create farm
  createFarm(data: FarmCreate): Promise<Farm> {
    return request.post('/farms', data)
  },

  // Update farm
  updateFarm(id: number, data: FarmUpdate): Promise<Farm> {
    return request.put(`/farms/${id}`, data)
  },

  // Delete farm
  deleteFarm(id: number): Promise<{ message: string }> {
    return request.delete(`/farms/${id}`)
  },
}
