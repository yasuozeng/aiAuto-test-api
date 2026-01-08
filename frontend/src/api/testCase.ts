/**
 * 测试用例API
 */
import { http } from './request'

export interface TestCase {
  id: number
  project_id: number
  folder_id?: number
  name: string
  description?: string
  case_type: string
  priority: string
  status: string
  setup_hooks: string
  teardown_hooks: string
  created_by?: number
  updated_by?: number
  created_at: string
  updated_at: string
}

export interface TestStep {
  id: number
  case_id: number
  api_id?: number
  step_order: number
  name: string
  step_type: string
  request_config: string
  extractors: string
  validators: string
  skip: boolean
  think_time: number
  created_at: string
  updated_at: string
}

export interface CreateTestCaseRequest {
  project_id: number
  name: string
  description?: string
  case_type?: string
  priority?: string
  status?: string
  folder_id?: number
  setup_hooks?: Array<{ type: string; expression: string }>
  teardown_hooks?: Array<{ type: string; expression: string }>
}

export interface UpdateTestCaseRequest {
  name?: string
  description?: string
  case_type?: string
  priority?: string
  status?: string
  folder_id?: number
  setup_hooks?: Array<{ type: string; expression: string }>
  teardown_hooks?: Array<{ type: string; expression: string }>
}

export interface AddStepRequest {
  name: string
  step_order: number
  api_id?: number
  step_type?: string
  request_config?: Record<string, any>
  extractors?: Array<{ variable_name: string; type: string; expression: string }>
  validators?: Array<{ type: string; operator: string; expected: any }>
  skip?: boolean
  think_time?: number
}

/**
 * 获取测试用例列表
 */
export const getTestCases = (projectId: number, params?: {
  folder_id?: number
  status?: string
  priority?: string
  case_type?: string
  keyword?: string
  skip?: number
  limit?: number
}) => {
  return http.get<{ items: TestCase[]; total: number }>(`/projects/${projectId}/test-cases`, { params })
}

/**
 * 创建测试用例
 */
export const createTestCase = (data: CreateTestCaseRequest) => {
  return http.post<TestCase>('/test-cases', data)
}

/**
 * 获取测试用例详情
 */
export const getTestCase = (id: number) => {
  return http.get<TestCase & { steps: TestStep[] }>(`/test-cases/${id}`)
}

/**
 * 更新测试用例
 */
export const updateTestCase = (id: number, data: UpdateTestCaseRequest) => {
  return http.put<TestCase>(`/test-cases/${id}`, data)
}

/**
 * 删除测试用例
 */
export const deleteTestCase = (id: number) => {
  return http.delete(`/test-cases/${id}`)
}

/**
 * 获取用例步骤列表
 */
export const getCaseSteps = (caseId: number) => {
  return http.get<TestStep[]>(`/test-cases/${caseId}/steps`)
}

/**
 * 添加步骤
 */
export const addStep = (caseId: number, data: AddStepRequest) => {
  return http.post<TestStep>(`/test-cases/${caseId}/steps`, data)
}

/**
 * 更新步骤
 */
export const updateStep = (stepId: number, data: Partial<AddStepRequest>) => {
  return http.put<TestStep>(`/test-cases/steps/${stepId}`, data)
}

/**
 * 删除步骤
 */
export const deleteStep = (stepId: number) => {
  return http.delete(`/test-cases/steps/${stepId}`)
}

/**
 * 复制用例
 */
export const copyTestCase = (caseId: number, data: { new_name: string; target_project_id?: number }) => {
  return http.post<TestCase>(`/test-cases/${caseId}/copy`, data)
}
