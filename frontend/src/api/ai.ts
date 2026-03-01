/**
 * AI Decision API
 * AI决策相关接口
 */
import request, { type PaginatedResponse } from './request'

// ==================== Types ====================

export type DecisionType =
  | 'irrigation'       // 灌溉
  | 'fertilization'    // 施肥
  | 'pest_control'     // 病虫害防治
  | 'harvest'          // 采收
  | 'yield_prediction' // 产量预测
  | 'planting'         // 种植建议

export type DecisionStatus =
  | 'pending'    // 待执行
  | 'executed'   // 已执行
  | 'dismissed'  // 已忽略
  | 'expired'    // 已过期

export interface AIDecision {
  id: number
  farm_id: number
  crop_id: number | null
  device_id: number | null
  decision_type: DecisionType
  title: string
  description: string | null
  recommendation: string
  action_params: Record<string, any> | null
  confidence: number
  priority: number
  status: DecisionStatus
  input_data: Record<string, any> | null
  weather_data: Record<string, any> | null
  executed_at: string | null
  execution_result: string | null
  valid_until: string | null
  created_at: string
  updated_at: string
}

export interface AIDecisionWithDetails extends AIDecision {
  farm_name: string | null
  crop_name: string | null
  device_name: string | null
}

export interface AIDecisionStats {
  total: number
  pending: number
  executed: number
  dismissed: number
  expired: number
  by_type: Record<string, number>
  by_priority: Record<string, number>
}

export interface AIDecisionGenerateRequest {
  farm_id?: number
  decision_types?: DecisionType[]
  force_regenerate?: boolean
}

export interface AIDecisionGenerateResponse {
  generated_count: number
  decisions: AIDecisionWithDetails[]
  message: string
}

export interface AIDecisionExecuteRequest {
  result_notes?: string
}

// ==================== Labels ====================

export const decisionTypeLabels: Record<DecisionType, string> = {
  irrigation: '灌溉决策',
  fertilization: '施肥建议',
  pest_control: '病虫害防治',
  harvest: '采收时机',
  yield_prediction: '产量预测',
  planting: '种植建议',
}

export const decisionStatusLabels: Record<DecisionStatus, string> = {
  pending: '待执行',
  executed: '已执行',
  dismissed: '已忽略',
  expired: '已过期',
}

export const priorityLabels: Record<number, string> = {
  1: '最低',
  2: '低',
  3: '普通',
  4: '高',
  5: '紧急',
}

// ==================== API Functions ====================

export const aiDecisionApi = {
  /**
   * 获取AI决策列表
   */
  getList(params?: {
    skip?: number
    limit?: number
    farm_id?: number
    decision_type?: DecisionType
    status?: DecisionStatus
    priority?: number
  }): Promise<PaginatedResponse<AIDecisionWithDetails>> {
    return request.get('/ai-decisions', { params })
  },

  /**
   * 获取AI决策详情
   */
  getById(id: number): Promise<AIDecisionWithDetails> {
    return request.get(`/ai-decisions/${id}`)
  },

  /**
   * 获取AI决策统计
   */
  getStats(farmId?: number): Promise<AIDecisionStats> {
    return request.get('/ai-decisions/stats', {
      params: farmId ? { farm_id: farmId } : undefined,
    })
  },

  /**
   * 获取实时AI决策
   */
  getRealtime(farmId?: number, limit?: number): Promise<AIDecisionWithDetails[]> {
    return request.get('/ai-decisions/realtime', {
      params: {
        ...(farmId && { farm_id: farmId }),
        ...(limit && { limit }),
      },
    })
  },

  /**
   * 生成AI决策
   */
  generate(data: AIDecisionGenerateRequest): Promise<AIDecisionGenerateResponse> {
    return request.post('/ai-decisions/generate', data)
  },

  /**
   * 执行AI决策
   */
  execute(id: number, data?: AIDecisionExecuteRequest): Promise<AIDecision> {
    return request.post(`/ai-decisions/${id}/execute`, data || {})
  },

  /**
   * 忽略AI决策
   */
  dismiss(id: number): Promise<AIDecision> {
    return request.post(`/ai-decisions/${id}/dismiss`)
  },

  /**
   * 删除AI决策
   */
  delete(id: number): Promise<{ message: string }> {
    return request.delete(`/ai-decisions/${id}`)
  },
}

// ==================== Helper Functions ====================

/**
 * 获取决策类型对应的颜色
 */
export function getDecisionTypeColor(type: DecisionType): string {
  const colors: Record<DecisionType, string> = {
    irrigation: '#409eff',
    fertilization: '#67c23a',
    pest_control: '#e6a23c',
    harvest: '#f56c6c',
    yield_prediction: '#909399',
    planting: '#00d4aa',
  }
  return colors[type] || '#909399'
}

/**
 * 获取决策状态对应的类型
 */
export function getDecisionStatusType(status: DecisionStatus): string {
  const types: Record<DecisionStatus, string> = {
    pending: 'warning',
    executed: 'success',
    dismissed: 'info',
    expired: 'danger',
  }
  return types[status] || 'info'
}

/**
 * 获取优先级对应的类型
 */
export function getPriorityType(priority: number): string {
  if (priority >= 5) return 'danger'
  if (priority >= 4) return 'warning'
  if (priority >= 3) return 'info'
  return 'success'
}

/**
 * 获取置信度百分比
 */
export function getConfidencePercent(confidence: number): string {
  return `${Math.round(confidence * 100)}%`
}
