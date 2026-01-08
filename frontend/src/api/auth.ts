/**
 * 认证相关API
 */
import { http } from './request'

export interface LoginRequest {
  username: string
  password: string
}

export interface LoginResponse {
  access_token: string
  token_type: string
  user: {
    id: number
    username: string
    email: string
    full_name: string
    is_active: boolean
    is_superuser: boolean
  }
}

export interface RegisterRequest {
  username: string
  email: string
  password: string
  full_name?: string
}

/**
 * 用户登录
 */
export const login = (data: LoginRequest) => {
  return http.post<LoginResponse>('/auth/login', data)
}

/**
 * 用户注册
 */
export const register = (data: RegisterRequest) => {
  return http.post<LoginResponse>('/auth/register', data)
}

/**
 * 用户登出
 */
export const logout = () => {
  return http.post('/auth/logout')
}

/**
 * 获取当前用户信息
 */
export const getCurrentUser = () => {
  return http.get<LoginResponse['user']>('/auth/me')
}
