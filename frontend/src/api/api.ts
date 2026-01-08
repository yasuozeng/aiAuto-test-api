/**
 * 接口管理API
 */
import { http } from './request'

export interface Api {
  id: number
  project_id: number
  folder_id?: number
  name: string
  path: string
  method: string
  description?: string
  request_params: string
  request_headers: string
  request_body?: string
  response_example?: string
  tags?: string
  created_at: string
  updated_at: string
}

export interface CreateApiRequest {
  project_id: number
  name: string
  path: string
  method: string
  description?: string
  folder_id?: number
  request_params?: Array<{ name: string; value: string; type?: string }>
  request_headers?: Record<string, string>
  request_body?: Record<string, any>
  response_example?: Record<string, any>
  tags?: string[]
}

export interface UpdateApiRequest {
  name?: string
  path?: string
  method?: string
  description?: string
  folder_id?: number
  request_params?: Array<{ name: string; value: string; type?: string }>
  request_headers?: Record<string, string>
  request_body?: Record<string, any>
  response_example?: Record<string, any>
  tags?: string[]
}

/**
 * 获取接口列表
 */
export const getApis = (projectId: number, params?: {
  folder_id?: number
  method?: string
  keyword?: string
  skip?: number
  limit?: number
}) => {
  return http.get<{ items: Api[]; total: number }>(`/projects/${projectId}/apis`, { params })
}

/**
 * 创建接口
 */
export const createApi = (data: CreateApiRequest) => {
  return http.post<Api>('/apis', data)
}

/**
 * 获取接口详情
 */
export const getApi = (id: number) => {
  return http.get<Api>(`/apis/${id}`)
}

/**
 * 更新接口
 */
export const updateApi = (id: number, data: UpdateApiRequest) => {
  return http.put<Api>(`/apis/${id}`, data)
}

/**
 * 删除接口
 */
export const deleteApi = (id: number) => {
  return http.delete(`/apis/${id}`)
}
