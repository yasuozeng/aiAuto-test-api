/**
 * 测试执行API
 */
import { http } from './request'

export interface ExecuteRequest {
  case_ids: number[]
  environment_id: number
  execution_name?: string
  config?: {
    concurrency?: number
    timeout?: number
    stop_on_failure?: boolean
  }
}

export interface ExecuteResponse {
  report_id: number
  status: string
  message: string
}

export interface ExecutionProgress {
  report_id: number
  status: string
  total_cases: number
  completed_cases: number
  total_steps: number
  completed_steps: number
  passed_steps: number
  failed_steps: number
  duration_ms: number
  started_at: string
  finished_at?: string
  error_message?: string
}

/**
 * 执行测试用例
 */
export const executeTests = (data: ExecuteRequest) => {
  return http.post<ExecuteResponse>('/test-executions/execute', data)
}

/**
 * 停止执行
 */
export const stopExecution = (reportId: number) => {
  return http.post(`/test-executions/${reportId}/stop`)
}

/**
 * 获取执行进度
 */
export const getExecutionProgress = (reportId: number) => {
  return http.get<ExecutionProgress>(`/test-executions/${reportId}/progress`)
}
