/**
 * API状态管理
 */
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { getApis, type Api } from '@/api/api'

export const useApiStore = defineStore('api', () => {
  // 状态
  const apis = ref<Api[]>([])
  const currentApi = ref<Api | null>(null)
  const loading = ref(false)
  const total = ref(0)

  // 筛选条件
  const filters = ref<{
    folder_id?: number
    method?: string
    keyword?: string
  }>({})

  // 分页
  const pagination = ref({
    page: 1,
    pageSize: 20,
  })

  // 计算属性
  const hasApis = computed(() => apis.value.length > 0)
  const totalPages = computed(() => Math.ceil(total.value / pagination.value.pageSize))

  // 方法
  /**
   * 获取API列表
   */
  const fetchApis = async (projectId: number) => {
    loading.value = true
    try {
      const data = await getApis(projectId, {
        ...filters.value,
        skip: (pagination.value.page - 1) * pagination.value.pageSize,
        limit: pagination.value.pageSize,
      })
      apis.value = data.items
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
   * 选择API
   */
  const selectApi = (api: Api) => {
    currentApi.value = api
  }

  /**
   * 清空当前API
   */
  const clearCurrentApi = () => {
    currentApi.value = null
  }

  /**
   * 根据ID获取API
   */
  const getApiById = (id: number) => {
    return apis.value.find(a => a.id === id)
  }

  return {
    // 状态
    apis,
    currentApi,
    loading,
    total,
    filters,
    pagination,
    // 计算属性
    hasApis,
    totalPages,
    // 方法
    fetchApis,
    setFilters,
    setPagination,
    selectApi,
    clearCurrentApi,
    getApiById,
  }
})
