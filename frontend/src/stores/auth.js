import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import api from '@/api/axios'

export const useAuthStore = defineStore('auth', () => {
  const user = ref(null)
  const token = ref(null)

  const isAuthenticated = computed(() => !!token.value)
  const isAdmin     = computed(() => user.value?.roles?.includes('admin') ?? false)
  const isModerator = computed(() => user.value?.roles?.includes('moderator') ?? false)
  const isStaff     = computed(() => isAdmin.value || isModerator.value)

  function initFromStorage() {
    const storedToken = localStorage.getItem('devlog_token')
    const storedUser = localStorage.getItem('devlog_user')
    if (storedToken && storedUser) {
      token.value = storedToken
      user.value = JSON.parse(storedUser)
    }
  }

  async function login(email, password) {
    const { data } = await api.post('/auth/login', { email, password })
    token.value = data.data.token
    user.value = data.data.user
    localStorage.setItem('devlog_token', data.data.token)
    localStorage.setItem('devlog_user', JSON.stringify(data.data.user))
  }

  async function register(username, email, password) {
    // Register creates the account; then auto-login
    await api.post('/auth/register', { username, email, password })
    await login(email, password)
  }

  function logout() {
    token.value = null
    user.value = null
    localStorage.removeItem('devlog_token')
    localStorage.removeItem('devlog_user')
  }

  async function refreshUser() {
    try {
      const { data } = await api.get('/auth/me')
      user.value = data.data
      localStorage.setItem('devlog_user', JSON.stringify(data.data))
    } catch {
      logout()
    }
  }

  return { user, token, isAuthenticated, isAdmin, isModerator, isStaff, initFromStorage, login, register, logout, refreshUser }
})
