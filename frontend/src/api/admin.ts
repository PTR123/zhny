import request from './request'

// 超级管理员仪表盘统计
export const getDashboardStats = () => {
  return request.get('/superadmin/dashboard')
}

// 获取所有用户（带过滤和搜索）
export const getAllUsers = (params: {
  skip?: number
  limit?: number
  role?: string
  is_active?: boolean
  search?: string
}) => {
  return request.get('/superadmin/users', { params })
}

// 修改用户角色
export const updateUserRole = (userId: number, role: string) => {
  return request.put(`/superadmin/users/${userId}/role`, { role })
}

// 修改用户状态
export const updateUserStatus = (userId: number, isActive: boolean) => {
  return request.put(`/superadmin/users/${userId}/status`, { is_active: isActive })
}

// 获取所有农场
export const getAllFarms = (params: { skip?: number; limit?: number }) => {
  return request.get('/superadmin/farms', { params })
}

// 获取所有设备
export const getAllDevices = (params: {
  skip?: number
  limit?: number
  status?: string
}) => {
  return request.get('/superadmin/devices', { params })
}

// 获取所有告警
export const getAllAlerts = (params: {
  skip?: number
  limit?: number
  is_active?: boolean
  severity?: string
}) => {
  return request.get('/superadmin/alerts', { params })
}
