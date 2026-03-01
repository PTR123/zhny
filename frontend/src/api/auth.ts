import request, { type PaginatedResponse } from './request'

// Types
export interface User {
  id: number
  username: string
  email: string
  full_name: string | null
  phone: string | null
  role: string
  is_active: boolean
  avatar: string | null
  created_at: string
  updated_at: string
}

export interface LoginCredentials {
  username: string
  password: string
}

export interface TokenResponse {
  access_token: string
  refresh_token: string
  token_type: string
}

export interface UserCreate {
  username: string
  email: string
  password: string
  full_name?: string
  phone?: string
  role?: string
}

export interface UserUpdate {
  email?: string
  full_name?: string
  phone?: string
  avatar?: string
}

// API functions
export const authApi = {
  // Login
  login(data: LoginCredentials): Promise<TokenResponse> {
    return request.post('/auth/login', data)
  },

  // Register
  register(data: UserCreate): Promise<User> {
    return request.post('/auth/register', data)
  },

  // Refresh token
  refreshToken(refreshToken: string): Promise<TokenResponse> {
    return request.post('/auth/refresh', null, {
      params: { refresh_token: refreshToken }
    })
  },

  // Get current user
  getCurrentUser(): Promise<User> {
    return request.get('/auth/me')
  },

  // Update current user
  updateCurrentUser(data: UserUpdate): Promise<User> {
    return request.put('/auth/me', data)
  },

  // Update password
  updatePassword(data: { old_password: string; new_password: string }): Promise<{ message: string }> {
    return request.put('/auth/me/password', data)
  },
}

export const userApi = {
  // Get users list
  getUsers(params?: {
    skip?: number
    limit?: number
    role?: string
    is_active?: boolean
  }): Promise<PaginatedResponse<User>> {
    return request.get('/users', { params })
  },

  // Get user by id
  getUser(id: number): Promise<User> {
    return request.get(`/users/${id}`)
  },

  // Create user
  createUser(data: UserCreate): Promise<User> {
    return request.post('/users', data)
  },

  // Update user
  updateUser(id: number, data: Partial<User>): Promise<User> {
    return request.put(`/users/${id}`, data)
  },

  // Delete user
  deleteUser(id: number): Promise<{ message: string }> {
    return request.delete(`/users/${id}`)
  },
}
