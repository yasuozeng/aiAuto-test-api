/**
 * 执行状态管理
 */
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { executeTests, getExecutionProgress, type ExecutionProgress } from '@/api/execution'

export const useExecutionStore = defineStore('execution', () => {
  // 状态
  const isExecuting = ref(false)
  const currentReportId = ref<number | null>(null)
  const progress = ref<ExecutionProgress | null>(null)
  const error = ref<string | null>(null)

  // WebSocket连接
  const websocket = ref<WebSocket | null>(null)

  // 计算属性
  const progressPercent = computed(() => {
    if (!progress.value) return 0
    const { total_cases, completed_cases } = progress.value
    return total_cases > 0 ? Math.round((completed_cases / total_cases) * 100) : 0
  })

  const statusText = computed(() => {
    if (!progress.value) return '未开始'
    const { status } = progress.value
    switch (status) {
      case 'running':
        return '执行中'
      case 'passed':
        return '已完成'
      case 'failed':
        return '失败'
      case 'stopped':
        return '已停止'
      default:
        return status
    }
  })

  // 方法
  /**
   * 开始执行
   */
  const startExecution = async (caseIds: number[], environmentId: number, executionName?: string) => {
    isExecuting.value = true
    error.value = null

    try {
      const data = await executeTests({
        case_ids: caseIds,
        environment_id: environmentId,
        execution_name: executionName,
      })

      currentReportId.value = data.report_id

      // 连接WebSocket获取实时进度
      connectWebSocket(data.report_id)

      return data
    } catch (err: any) {
      error.value = err.message || '执行失败'
      isExecuting.value = false
      throw err
    }
  }

  /**
   * 停止执行
   */
  const stopExecution = async () => {
    if (!currentReportId.value) return

    try {
      await executeTests.stop(currentReportId.value)
      disconnectWebSocket()
      isExecuting.value = false
    } catch (err: any) {
      error.value = err.message || '停止失败'
      throw err
    }
  }

  /**
   * 获取执行进度
   */
  const fetchProgress = async () => {
    if (!currentReportId.value) return

    try {
      const data = await getExecutionProgress(currentReportId.value)
      progress.value = data

      if (data.status !== 'running') {
        isExecuting.value = false
        disconnectWebSocket()
      }
    } catch (err: any) {
      error.value = err.message || '获取进度失败'
    }
  }

  /**
   * 连接WebSocket
   */
  const connectWebSocket = (reportId: number) => {
    const wsUrl = `ws://localhost:8000/api/v1/ws/reports/${reportId}`
    websocket.value = new WebSocket(wsUrl)

    websocket.value.onopen = () => {
      console.log('WebSocket connected')
    }

    websocket.value.onmessage = (event) => {
      try {
        const message = JSON.parse(event.data)

        switch (message.type) {
          case 'progress':
            progress.value = message.data
            break
          case 'step_result':
            // 处理步骤结果
            break
          case 'completion':
            progress.value = {
              ...progress.value!,
              ...message.data,
            }
            isExecuting.value = false
            disconnectWebSocket()
            break
          case 'error':
            error.value = message.data.error
            isExecuting.value = false
            disconnectWebSocket()
            break
        }
      } catch (err) {
        console.error('WebSocket message error:', err)
      }
    }

    websocket.value.onerror = (err) => {
      console.error('WebSocket error:', err)
      error.value = 'WebSocket连接错误'
    }

    websocket.value.onclose = () => {
      console.log('WebSocket closed')
    }
  }

  /**
   * 断开WebSocket
   */
  const disconnectWebSocket = () => {
    if (websocket.value) {
      websocket.value.close()
      websocket.value = null
    }
  }

  /**
   * 重置状态
   */
  const reset = () => {
    isExecuting.value = false
    currentReportId.value = null
    progress.value = null
    error.value = null
    disconnectWebSocket()
  }

  return {
    // 状态
    isExecuting,
    currentReportId,
    progress,
    error,
    // 计算属性
    progressPercent,
    statusText,
    // 方法
    startExecution,
    stopExecution,
    fetchProgress,
    connectWebSocket,
    disconnectWebSocket,
    reset,
  }
})
