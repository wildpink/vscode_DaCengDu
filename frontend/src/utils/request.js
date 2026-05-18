import axios from 'axios'
import { ElMessage } from 'element-plus'
import { useUserStore } from '@/stores/user'
import router from '@/router'
import { logApiRequest, logApiResponse, logApiError, createModuleLogger } from './logger'

const requestLogger = createModuleLogger('Request')

// 防止重复处理 401
let isLoggingOut = false

// 创建 axios 实例
const service = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api',
  timeout: 30000
})

// 请求拦截器
service.interceptors.request.use(
  config => {
    // 记录请求开始时间
    config.metadata = { startTime: Date.now() }

    const userStore = useUserStore()
    if (userStore.token) {
      config.headers['Authorization'] = `Bearer ${userStore.token}`
    }

    // 记录 API 请求日志
    logApiRequest(config)

    return config
  },
  error => {
    requestLogger.error('请求拦截器错误', error)
    return Promise.reject(error)
  }
)

// 响应拦截器
service.interceptors.response.use(
  response => {
    // 计算请求耗时
    const endTime = Date.now()
    const duration = endTime - (response.config.metadata?.startTime || endTime)
    response.config.metadata = { ...response.config.metadata, duration }

    const res = response.data

    // 记录 API 响应日志
    logApiResponse(response)

    // 如果响应包含 code 字段，统一处理
    if (res.hasOwnProperty('code')) {
      if (res.code !== 200 && res.code !== 201) {
        ElMessage.error(res.message || '请求失败')

        // 401: 未授权，跳转登录页
        if (res.code === 401) {
          if (!isLoggingOut) {
            isLoggingOut = true
            requestLogger.warn('401 未授权响应', { url: response.config.url })
            const userStore = useUserStore()
            userStore.logout().finally(() => {
              router.push('/login')
              setTimeout(() => { isLoggingOut = false }, 1000)
            })
          }
        }

        return Promise.reject(new Error(res.message || '请求失败'))
      }
      return res
    }

    return response
  },
  error => {
    // 计算请求耗时
    const endTime = Date.now()
    const duration = endTime - (error.config?.metadata?.startTime || endTime)

    // 记录 API 错误日志
    logApiError(error)

    requestLogger.error('请求错误', error, {
      url: error.config?.url,
      method: error.config?.method,
      duration: `${duration}ms`
    })

    if (error.response) {
      const { status, data } = error.response

      if (status === 401) {
        if (!isLoggingOut) {
          isLoggingOut = true
          ElMessage.error('登录已过期，请重新登录')
          const userStore = useUserStore()
          userStore.logout().finally(() => {
            router.push('/login')
            setTimeout(() => { isLoggingOut = false }, 1000)
          })
        }
      } else if (status === 403) {
        ElMessage.error('权限不足')
      } else if (status === 404) {
        ElMessage.error('请求的资源不存在')
      } else if (status === 500) {
        ElMessage.error('服务器错误')
      } else {
        ElMessage.error(data?.message || '请求失败')
      }
    } else if (error.message.includes('timeout')) {
      ElMessage.error('请求超时')
      requestLogger.warn('请求超时', { url: error.config?.url })
    } else if (error.message.includes('Network Error')) {
      ElMessage.error('网络错误，请检查网络连接')
      requestLogger.error('网络错误', error)
    } else {
      ElMessage.error('请求失败')
    }

    return Promise.reject(error)
  }
)

export default service
