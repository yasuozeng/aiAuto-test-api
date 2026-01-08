/**
 * 报告管理API
 */
import { http } from './request'

export interface TestReport {
  id: number
  project_id: number
  schedule_id?: number
  environment_id?: number
  name: string
  execution_type: string
  status: string
  total_cases: number
  passed_cases: number
  failed_cases: number
  skipped_cases: number
  total_steps: number
  passed_steps: number
  failed_steps: number
  duration_ms: number
  error_message?: string
  statistics: string
  created_by?: number
  started_at: string
  finished_at?: string
  created_at: string
}

export interface ReportStatistics {
  total_cases: number
  passed_cases: number
  failed_cases: number
  skipped_cases: number
  case_pass_rate: number
  total_steps: number
  passed_steps: number
  failed_steps: number
  step_pass_rate: number
  duration_ms: number
  duration_seconds: number
}

/**
 * 获取报告列表
 */
export const getReports = (projectId: number, params?: {
  status?: string
  execution_type?: string
  schedule_id?: number
  skip?: number
  limit?: number
}) => {
  return http.get<{ items: TestReport[]; total: number }>(`/projects/${projectId}/reports`, { params })
}

/**
 * 获取报告详情
 */
export const getReport = (id: number) => {
  return http.get<TestReport>(`/reports/${id}`)
}

/**
 * 获取报告统计
 */
export const getReportStatistics = (id: number) => {
  return http.get<ReportStatistics>(`/reports/${id}/statistics`)
}

/**
 * 删除报告
 */
export const deleteReport = (id: number) => {
  return http.delete(`/reports/${id}`)
}

/**
 * 导出报告
 */
export const exportReport = (id: number, params: {
  format: 'html' | 'pdf' | 'json'
  include_details?: boolean
  include_statistics?: boolean
}) => {
  return http.post(`/reports/${id}/export`, params, { responseType: 'blob' })
}
