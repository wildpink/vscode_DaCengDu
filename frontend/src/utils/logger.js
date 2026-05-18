/**
 * 前端日志工具
 */

// 日志级别
export const LogLevel = {
  DEBUG: 'debug',
  INFO: 'info',
  WARN: 'warn',
  ERROR: 'error'
}

// 日志配置
const config = {
  enable: true,           // 是否启用日志
  level: LogLevel.DEBUG,  // 日志级别
  enableConsole: true,    // 是否输出到控制台
  enableStorage: true,    // 是否存储到 localStorage
  maxStorageSize: 100,    // 最大存储条数
  apiEndpoint: '/api/logs/', // 日志上报接口
  enableApiReport: false,  // 是否启用 API 上报（生产环境可开启）
  reportThreshold: LogLevel.ERROR // 上报阈值（只上报 ERROR 及以上级别）
}

/**
 * 日志记录器类
 */
class Logger {
  constructor() {
    this.logs = []
    this.loadFromStorage()
  }

  /**
   * 生成日志唯一 ID
   */
  generateId() {
    return `${Date.now()}_${Math.random().toString(36).substring(2, 11)}`
  }

  /**
   * 格式化时间戳
   */
  formatTimestamp(timestamp) {
    const date = new Date(timestamp)
    const year = date.getFullYear()
    const month = String(date.getMonth() + 1).padStart(2, '0')
    const day = String(date.getDate()).padStart(2, '0')
    const hours = String(date.getHours()).padStart(2, '0')
    const minutes = String(date.getMinutes()).padStart(2, '0')
    const seconds = String(date.getSeconds()).padStart(2, '0')
    const milliseconds = String(date.getMilliseconds()).padStart(3, '0')
    return `${year}-${month}-${day} ${hours}:${minutes}:${seconds}.${milliseconds}`
  }

  /**
   * 获取日志级别优先级
   */
  getLevelPriority(level) {
    const priorities = {
      [LogLevel.DEBUG]: 0,
      [LogLevel.INFO]: 1,
      [LogLevel.WARN]: 2,
      [LogLevel.ERROR]: 3
    }
    return priorities[level] || 0
  }

  /**
   * 判断是否应该记录日志
   */
  shouldLog(level) {
    return config.enable && this.getLevelPriority(level) >= this.getLevelPriority(config.level)
  }

  /**
   * 判断是否应该上报日志
   */
  shouldReport(level) {
    return config.enableApiReport && this.getLevelPriority(level) >= this.getLevelPriority(config.reportThreshold)
  }

  /**
   * 记录日志
   */
  log(level, module, message, data = null, error = null) {
    if (!this.shouldLog(level)) {
      return
    }

    const logEntry = {
      id: this.generateId(),
      timestamp: Date.now(),
      formattedTime: this.formatTimestamp(Date.now()),
      level: level,
      module: module,
      message: message,
      data: data,
      error: error ? {
        name: error.name,
        message: error.message,
        stack: error.stack
      } : null,
      userAgent: navigator.userAgent,
      url: window.location.href,
      userId: this.getUserId()
    }

    // 添加到内存日志
    this.logs.push(logEntry)

    // 限制内存日志数量
    if (this.logs.length > 1000) {
      this.logs.shift()
    }

    // 输出到控制台
    if (config.enableConsole) {
      this.logToConsole(logEntry)
    }

    // 存储到 localStorage
    if (config.enableStorage) {
      this.saveToStorage()
    }

    // 上报到服务器
    if (this.shouldReport(level)) {
      this.reportToServer(logEntry)
    }
  }

  /**
   * 输出到控制台
   */
  logToConsole(logEntry) {
    const consoleMethod = logEntry.level === LogLevel.DEBUG ? 'log' : logEntry.level
    const prefix = `[${logEntry.formattedTime}] [${logEntry.level.toUpperCase()}] [${logEntry.module}]`

    if (logEntry.error) {
      console[consoleMethod](prefix, logEntry.message, logEntry.error, logEntry.data)
    } else {
      console[consoleMethod](prefix, logEntry.message, logEntry.data)
    }
  }

  /**
   * 存储到 localStorage
   */
  saveToStorage() {
    try {
      const logsToSave = this.logs.slice(-config.maxStorageSize)
      localStorage.setItem('app_logs', JSON.stringify(logsToSave))
    } catch (e) {
      // localStorage 可能已满
      console.warn('Failed to save logs to localStorage:', e)
    }
  }

  /**
   * 从 localStorage 加载日志
   */
  loadFromStorage() {
    try {
      const storedLogs = localStorage.getItem('app_logs')
      if (storedLogs) {
        this.logs = JSON.parse(storedLogs)
      }
    } catch (e) {
      console.warn('Failed to load logs from localStorage:', e)
    }
  }

  /**
   * 上报到服务器
   */
  async reportToServer(logEntry) {
    try {
      // 使用 sendBeacon 或 fetch 上报
      if (navigator.sendBeacon) {
        const blob = new Blob([JSON.stringify(logEntry)], { type: 'application/json' })
        navigator.sendBeacon(config.apiEndpoint, blob)
      } else {
        fetch(config.apiEndpoint, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json'
          },
          body: JSON.stringify(logEntry),
          keepalive: true
        }).catch(err => {
          console.warn('Failed to report log to server:', err)
        })
      }
    } catch (e) {
      console.warn('Failed to report log to server:', e)
    }
  }

  /**
   * 获取用户 ID
   */
  getUserId() {
    try {
      const userInfo = localStorage.getItem('user')
      if (userInfo) {
        const user = JSON.parse(userInfo)
        return user.id || null
      }
    } catch (e) {
      // ignore
    }
    return null
  }

  /**
   * 获取所有日志
   */
  getLogs(filter = null) {
    if (filter) {
      return this.logs.filter(filter)
    }
    return this.logs
  }

  /**
   * 清空日志
   */
  clearLogs() {
    this.logs = []
    localStorage.removeItem('app_logs')
  }

  /**
   * 导出日志
   */
  exportLogs() {
    const dataStr = JSON.stringify(this.logs, null, 2)
    const dataBlob = new Blob([dataStr], { type: 'application/json' })
    const url = URL.createObjectURL(dataBlob)
    const link = document.createElement('a')
    link.href = url
    link.download = `logs_${Date.now()}.json`
    link.click()
    URL.revokeObjectURL(url)
  }

  /**
   * DEBUG 级别日志
   */
  debug(module, message, data) {
    this.log(LogLevel.DEBUG, module, message, data)
  }

  /**
   * INFO 级别日志
   */
  info(module, message, data) {
    this.log(LogLevel.INFO, module, message, data)
  }

  /**
   * WARN 级别日志
   */
  warn(module, message, data) {
    this.log(LogLevel.WARN, module, message, data)
  }

  /**
   * ERROR 级别日志
   */
  error(module, message, error = null, data = null) {
    this.log(LogLevel.ERROR, module, message, data, error)
  }
}

// 创建全局日志实例
const logger = new Logger()

// 模块日志记录器
export const createModuleLogger = (moduleName) => ({
  debug: (message, data) => logger.debug(moduleName, message, data),
  info: (message, data) => logger.info(moduleName, message, data),
  warn: (message, data) => logger.warn(moduleName, message, data),
  error: (message, error, data) => logger.error(moduleName, message, error, data)
})

// API 请求日志
export const logApiRequest = (config) => {
  logger.info('API', `${config.method?.toUpperCase()} ${config.url}`, {
    headers: config.headers,
    params: config.params,
    data: config.data
  })
}

// API 响应日志
export const logApiResponse = (response) => {
  const duration = response.config.metadata?.duration || 0
  logger.info('API', `${response.config.method?.toUpperCase()} ${response.config.url} - ${response.status}`, {
    duration: `${duration}ms`,
    status: response.status,
    dataSize: JSON.stringify(response.data).length
  })

  // 性能警告
  if (duration > 3000) {
    logger.warn('API', `慢接口: ${response.config.url} 耗时 ${duration}ms`)
  }
}

// API 错误日志
export const logApiError = (error) => {
  const url = error.config?.url || 'unknown'
  const method = error.config?.method?.toUpperCase() || 'unknown'
  logger.error('API', `API 错误: ${method} ${url}`, error, {
    status: error.response?.status,
    statusText: error.response?.statusText,
    data: error.response?.data
  })
}

// 业务操作日志
export const logBusinessOperation = (operation, details) => {
  logger.info('Business', `${operation}`, details)
}

// 页面访问日志
export const logPageView = (to, from) => {
  logger.info('Router', `页面跳转: ${from?.path || '/'} -> ${to.path}`, {
    to: to.path,
    from: from?.path || '/',
    params: to.params,
    query: to.query
  })
}

// 用户操作日志
export const logUserAction = (action, target, details) => {
  logger.info('UserAction', `${action} - ${target}`, details)
}

// 错误边界日志
export const logErrorBoundary = (error, componentStack) => {
  logger.error('ErrorBoundary', 'Vue 错误捕获到错误', error, {
    componentStack: componentStack
  })
}

// 导出日志实例和配置
export default logger
export { config as loggerConfig, Logger }
