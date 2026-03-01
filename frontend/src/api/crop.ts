import request, { type PaginatedResponse } from './request'

// Types
export interface Crop {
  id: number
  name: string
  variety: string | null
  category: string
  farm_id: number
  plot_number: string | null
  planting_area: number | null
  planting_date: string | null
  expected_harvest_date: string | null
  actual_harvest_date: string | null
  status: string
  growth_stage: string | null
  growth_days: number
  expected_yield: number | null
  actual_yield: number | null
  user_id: number
  notes: string | null
  created_at: string
  updated_at: string
}

export interface CropStats {
  total: number
  by_status: Record<string, number>
  by_category: Record<string, number>
}

export interface CropCreate {
  name: string
  variety?: string
  category?: string
  farm_id: number
  plot_number?: string
  planting_area?: number
  planting_date?: string
  expected_harvest_date?: string
  expected_yield?: number
  notes?: string
}

export interface CropUpdate {
  name?: string
  variety?: string
  category?: string
  plot_number?: string
  planting_area?: number
  planting_date?: string
  expected_harvest_date?: string
  actual_harvest_date?: string
  status?: string
  growth_stage?: string
  growth_days?: number
  expected_yield?: number
  actual_yield?: number
  notes?: string
}

// Crop status labels
export const cropStatusLabels: Record<string, string> = {
  planned: '计划中',
  planted: '已种植',
  growing: '生长中',
  flowering: '开花期',
  fruiting: '结果期',
  harvesting: '收获期',
  completed: '已完成',
  failed: '失败',
}

// Crop category labels
export const cropCategoryLabels: Record<string, string> = {
  vegetable: '蔬菜',
  fruit: '水果',
  grain: '谷物',
  legume: '豆类',
  root: '根茎类',
  other: '其他',
}

// API functions
export const cropApi = {
  // Get crops list
  getCrops(params?: {
    skip?: number
    limit?: number
    farm_id?: number
    status?: string
    category?: string
  }): Promise<PaginatedResponse<Crop>> {
    return request.get('/crops', { params })
  },

  // Get crop statistics
  getCropStats(): Promise<CropStats> {
    return request.get('/crops/stats')
  },

  // Get crop by id
  getCrop(id: number): Promise<Crop> {
    return request.get(`/crops/${id}`)
  },

  // Create crop
  createCrop(data: CropCreate): Promise<Crop> {
    return request.post('/crops', data)
  },

  // Update crop
  updateCrop(id: number, data: CropUpdate): Promise<Crop> {
    return request.put(`/crops/${id}`, data)
  },

  // Delete crop
  deleteCrop(id: number): Promise<{ message: string }> {
    return request.delete(`/crops/${id}`)
  },
}
