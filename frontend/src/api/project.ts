/**
 * 项目管理API
 */
import { http } from './request'

export interface Project {
  id: number
  name: string
  description?: string
  owner_id?: number
  is_public: boolean
  created_at: string
  updated_at: string
}

export interface CreateProjectRequest {
  name: string
  description?: string
}

export interface UpdateProjectRequest {
  name?: string
  description?: string
}

export interface Environment {
  id: number
  project_id: number
  name: string
  base_url: string
  variables: string
  headers: string
  is_default: boolean
  created_at: string
  updated_at: string
}

export interface CreateEnvironmentRequest {
  project_id: number
  name: string
  base_url: string
  variables?: Record<string, any>
  headers?: Record<string, string>
  is_default?: boolean
}

/**
 * 获取项目列表
 */
export const getProjects = (params?: { skip?: number; limit?: number }) => {
  return http.get<{ items: Project[]; total: number }>('/projects', { params })
}

/**
 * 创建项目
 */
export const createProject = (data: CreateProjectRequest) => {
  return http.post<Project>('/projects', data)
}

/**
 * 获取项目详情
 */
export const getProject = (id: number) => {
  return http.get<Project>(`/projects/${id}`)
}

/**
 * 更新项目
 */
export const updateProject = (id: number, data: UpdateProjectRequest) => {
  return http.put<Project>(`/projects/${id}`, data)
}

/**
 * 删除项目
 */
export const deleteProject = (id: number) => {
  return http.delete(`/projects/${id}`)
}

/**
 * 获取项目环境列表
 */
export const getEnvironments = (projectId: number) => {
  return http.get<Environment[]>(`/projects/${projectId}/environments`)
}

/**
 * 创建环境
 */
export const createEnvironment = (data: CreateEnvironmentRequest) => {
  return http.post<Environment>('/environments', data)
}

/**
 * 更新环境
 */
export const updateEnvironment = (id: number, data: Partial<CreateEnvironmentRequest>) => {
  return http.put<Environment>(`/environments/${id}`, data)
}

/**
 * 删除环境
 */
export const deleteEnvironment = (id: number) => {
  return http.delete(`/environments/${id}`)
}
