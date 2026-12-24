import axios from 'axios'
import { showToast } from 'vant'

const http = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api',
  timeout: 30000,
})

// 请求拦截：统一附加 Authorization
http.interceptors.request.use((config) => {
  const token = localStorage.getItem('user-store')
  if (token) {
    try {
      const parsed = JSON.parse(token)
      const value = parsed?.token || parsed?.state?.token
      if (value) config.headers.Authorization = `Bearer ${value}`
    } catch {
      // 忽略损坏的本地缓存
    }
  }
  return config
})

// 响应拦截：统一错误提示与 401 处理
http.interceptors.response.use(
  (response) => response,
  (error) => {
    const status = error.response?.status
    const message = error.response?.data?.message
    if (status === 401) {
      localStorage.removeItem('user-store')
      showToast('登录已过期，请重新登录')
      if (window.location.pathname !== '/login') {
        window.location.href = '/login'
      }
    } else if (message && status && status >= 400) {
      showToast(message)
    }
    return Promise.reject(error)
  }
)

export default http
