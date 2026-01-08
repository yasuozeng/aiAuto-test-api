/**
 * 用例状态管理
 */
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { getTestCases, createTestCase, type TestCase, type CreateTestCaseRequest } from '@/api/testCase'

export const useCaseStore = defineStore('case', () => {
  // 状态
  const cases = ref<TestCase[]>([])
  const currentCase = ref<TestCase | null>(null)
  const loading = ref(false)
  const total = ref(0)

  // 筛选条件
  const filters = ref<{
    projectId?: number
    keyword?: string
    type?: string
    priority?: string
    status?: string
  }>({})

  // 分页
  const pagination = ref({
    page: 1,
    pageSize: 20,
  })

  // 计算属性
  const hasCases = computed(() => cases.value.length > 0)
  const totalPages = computed(() => Math.ceil(total.value / pagination.value.pageSize))

  // 方法
  /**
   * 获取用例列表
   */
  const fetchCases = async (projectId: number) => {
    loading.value = true
    try {
      const data = await getTestCases(projectId, {
        ...filters.value,
        skip: (pagination.value.page - 1) * pagination.value.pageSize,
        limit: pagination.value.pageSize,
      })
      cases.value = data.items
      total.value = data.total
      return data
    } finally {
      loading.value = false
    }
  }

  /**
   * 设置筛选条件
   */
  const setFilters = (newFilters: typeof filters.value) => {
    filters.value = { ...filters.value, ...newFilters }
    pagination.value.page = 1 // 重置到第一页
  }

  /**
   * 设置分页
   */
  const setPagination = (page: number, pageSize?: number) => {
    pagination.value.page = page
    if (pageSize) {
      pagination.value.pageSize = pageSize
    }
  }

  /**
   * 选择用例
   */
  const selectCase = (testCase: TestCase) => {
    currentCase.value = testCase
  }

  /**
   * 清空当前用例
   */
  const clearCurrentCase = () => {
    currentCase.value = null
  }

  /**
   * 创建新用例
   */
  const createNewCase = async (projectId: number, caseData: CreateTestCaseRequest) => {
    loading.value = true
    try {
      const newCase = await createTestCase(projectId, caseData)
      // 添加到列表开头
      cases.value.unshift(newCase)
      total.value += 1
      return newCase
    } finally {
      loading.value = false
    }
  }

  /**
   * 根据ID获取用例
   */
  const getCaseById = (id: number) => {
    return cases.value.find(c => c.id === id)
  }

  return {
    // 状态
    cases,
    currentCase,
    loading,
    total,
    filters,
    pagination,
    // 计算属性
    hasCases,
    totalPages,
    // 方法
    fetchCases,
    setFilters,
    setPagination,
    selectCase,
    clearCurrentCase,
    createNewCase,
    getCaseById,
  }
})