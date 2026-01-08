/**
 * Axios HTTP请求封装
 * 统一处理请求拦截、响应拦截、错误处理
 */
import axios, { AxiosInstance, AxiosRequestConfig, AxiosResponse, AxiosError } from 'axios'

// 响应数据接口
export interface ApiResponse<T = any> {
  code: number
  message: string
  data: T
}

// 创建Axios实例
const service: AxiosInstance = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api/v1',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
})

// 请求拦截器
service.interceptors.request.use(
  (config: AxiosRequestConfig) => {
    // 从localStorage获取token
    const token = localStorage.getItem('access_token')
    if (token && config.headers) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error: AxiosError) => {
    console.error('Request error:', error)
    return Promise.reject(error)
  }
)

// 响应拦截器
service.interceptors.response.use(
  (response: AxiosResponse) => {
    const res = response.data

    // 如果响应包含code字段，进行统一处理
    if (res.hasOwnProperty('code')) {
      if (res.code === 0) {
        return res.data
      } else {
        // 业务错误
        const error = new Error(res.message || '请求失败')
        console.error('Business error:', error)
        return Promise.reject(error)
      }
    }

    // 直接返回响应数据
    return response.data
  },
  (error: AxiosError) => {
    console.error('Response error:', error)

    // HTTP错误处理
    if (error.response) {
      const { status, data } = error.response

      switch (status) {
        case 401:
          // 未授权，跳转到登录页
          localStorage.removeItem('access_token')
          window.location.href = '/login'
          break
        case 403:
          console.error('没有权限访问')
          break
        case 404:
          console.error('请求的资源不存在')
          break
        case 500:
          console.error('服务器错误')
          break
        default:
          console.error(`HTTP Error: ${status}`)
      }

      // 返回详细的错误信息
      return Promise.reject({
        status,
        message: data?.message || '请求失败',
        data: data?.data
      })
    } else if (error.request) {
      // 请求已发送但没有收到响应
      console.error('Network error: No response received')
      return Promise.reject({
        status: 0,
        message: '网络错误，请检查网络连接',
        data: null
      })
    } else {
      // 请求配置错误
      console.error('Request config error:', error.message)
      return Promise.reject({
        status: 0,
        message: '请求配置错误',
        data: null
      })
    }
  }
)

/**
 * 通用请求方法
 */
export const http = {
  get<T = any>(url: string, config?: AxiosRequestConfig): Promise<T> {
    return service.get(url, config)
  },

  post<T = any>(url: string, data?: any, config?: AxiosRequestConfig): Promise<T> {
    return service.post(url, data, config)
  },

  put<T = any>(url: string, data?: any, config?: AxiosRequestConfig): Promise<T> {
    return service.put(url, data, config)
  },

  delete<T = any>(url: string, config?: AxiosRequestConfig): Promise<T> {
    return service.delete(url, config)
  },

  patch<T = any>(url: string, data?: any, config?: AxiosRequestConfig): Promise<T> {
    return service.patch(url, data, config)
  },
}

export default service
