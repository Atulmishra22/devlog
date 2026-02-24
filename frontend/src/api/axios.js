import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  headers: { 'Content-Type': 'application/json' },
})

// Attach JWT to every request
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('devlog_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Handle 401 / suspended-403 globally — clear auth and redirect
api.interceptors.response.use(
  (response) => response,
  (error) => {
    const status = error.response?.status
    const msg    = error.response?.data?.error ?? ''

    if (status === 401) {
      localStorage.removeItem('devlog_token')
      localStorage.removeItem('devlog_user')
      window.location.href = '/login'
    } else if (status === 403 && msg.toLowerCase().includes('suspended')) {
      localStorage.removeItem('devlog_token')
      localStorage.removeItem('devlog_user')
      window.location.href = '/login?suspended=1'
    }
    return Promise.reject(error)
  },
)

export default api
