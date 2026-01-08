/**
 * 定时任务API
 */
import { http } from './request'

export interface Schedule {
  id: number
  project_id: number
  name: string
  cron_expression: string
  case_ids: string
  environment_id?: number
  is_enabled: boolean
  next_run_time?: string
  last_run_time?: string
  notification_config: string
  created_by?: number
  created_at: string
  updated_at: string
}

export interface CreateScheduleRequest {
  project_id: number
  name: string
  cron_expression: string
  case_ids: number[]
  environment_id?: number
  notification_config?: Record<string, any>
}

export interface UpdateScheduleRequest {
  name?: string
  cron_expression?: string
  case_ids?: number[]
  environment_id?: number
  notification_config?: Record<string, any>
}

/**
 * 获取定时任务列表
 */
export const getSchedules = (projectId?: number, params?: {
  is_enabled?: boolean
  skip?: number
  limit?: number
}) => {
  const url = projectId ? `/projects/${projectId}/schedules` : '/schedules'
  return http.get<{ items: Schedule[]; total: number }>(url, { params })
}

/**
 * 创建定时任务
 */
export const createSchedule = (data: CreateScheduleRequest) => {
  return http.post<Schedule>('/schedules', data)
}

/**
 * 获取定时任务详情
 */
export const getSchedule = (id: number) => {
  return http.get<Schedule>(`/schedules/${id}`)
}

/**
 * 更新定时任务
 */
export const updateSchedule = (id: number, data: UpdateScheduleRequest) => {
  return http.put<Schedule>(`/schedules/${id}`, data)
}

/**
 * 删除定时任务
 */
export const deleteSchedule = (id: number) => {
  return http.delete(`/schedules/${id}`)
}

/**
 * 启用/禁用定时任务
 */
export const toggleSchedule = (id: number, enabled: boolean) => {
  return http.post<Schedule>(`/schedules/${id}/toggle`, { enabled })
}

/**
 * 验证Cron表达式
 */
export const validateCron = (cronExpression: string) => {
  return http.post<{
    valid: boolean
    error?: string
    next_run_times: string[]
  }>('/schedules/validate-cron', { cron_expression: cronExpression })
}
