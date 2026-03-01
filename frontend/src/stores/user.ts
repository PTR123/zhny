import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { authApi, type User, type LoginCredentials, type TokenResponse } from '@/api/auth'

export const useUserStore = defineStore('user', () => {
  // State
  const user = ref<User | null>(null)
  const accessToken = ref<string | null>(localStorage.getItem('access_token'))
  const refreshToken = ref<string | null>(localStorage.getItem('refresh_token'))

  // Getters
  const isLoggedIn = computed(() => !!accessToken.value)
  const userName = computed(() => user.value?.full_name || user.value?.username || '用户')
  const userRole = computed(() => user.value?.role || 'user')

  // Actions
  async function login(credentials: LoginCredentials) {
    const response: TokenResponse = await authApi.login(credentials)

    accessToken.value = response.access_token
    refreshToken.value = response.refresh_token

    localStorage.setItem('access_token', response.access_token)
    localStorage.setItem('refresh_token', response.refresh_token)

    await fetchUserInfo()
  }

  async function register(data: any) {
    await authApi.register(data)
  }

  async function logout() {
    user.value = null
    accessToken.value = null
    refreshToken.value = null

    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
  }

  async function fetchUserInfo() {
    if (!accessToken.value) return

    try {
      user.value = await authApi.getCurrentUser()
    } catch (error) {
      logout()
      throw error
    }
  }

  async function updateProfile(data: any) {
    user.value = await authApi.updateCurrentUser(data)
  }

  async function changePassword(oldPassword: string, newPassword: string) {
    await authApi.updatePassword({
      old_password: oldPassword,
      new_password: newPassword,
    })
  }

  // Initialize user info if token exists
  if (accessToken.value) {
    fetchUserInfo().catch(() => {
      // Token invalid, clear it
      logout()
    })
  }

  return {
    // State
    user,
    accessToken,
    refreshToken,
    // Getters
    isLoggedIn,
    userName,
    userRole,
    // Actions
    login,
    register,
    logout,
    fetchUserInfo,
    updateProfile,
    changePassword,
  }
})
