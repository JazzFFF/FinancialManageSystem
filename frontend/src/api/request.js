/**
 * axios 封装：baseURL、凭证、401/403 处理、统一响应。
 */
import axios from 'axios'
import { ElMessage } from 'element-plus'
import router from '@/router'

const request = axios.create({
  baseURL: '/api/v1',
  timeout: 20000,
  withCredentials: true,
  headers: { 'Content-Type': 'application/json' },
})

request.interceptors.request.use((config) => {
  if (config.data && config.data instanceof FormData) {
    delete config.headers['Content-Type']
  }
  return config
})

request.interceptors.response.use(
  (res) => {
    const data = res.data
    if (data && data.status === 'error') {
      ElMessage.error(data.message || data.error || '请求失败')
      return Promise.reject(data)
    }
    return res.data
  },
  (err) => {
    if (err.response) {
      if (err.response.status === 401) {
        router.push('/login')
        ElMessage.warning('请先登录')
      } else if (err.response.status === 403) {
        ElMessage.error('无权限')
      } else {
        const msg = err.response.data?.message || err.response.data?.error || err.message
        ElMessage.error(msg || '请求失败')
      }
    } else {
      ElMessage.error(err.message || '网络错误')
    }
    return Promise.reject(err)
  }
)

export default request
