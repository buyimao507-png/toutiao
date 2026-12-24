/**
 * API配置文件
 * 使用相对路径 /api，由 Vite 开发服务器代理到后端，生产环境可配置 VITE_API_BASE_URL
 */
export const apiConfig = {
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api',
}
