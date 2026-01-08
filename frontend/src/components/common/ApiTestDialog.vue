<!--
API快速测试对话框
-->
<template>
  <el-dialog
    :model-value="modelValue"
    @update:model-value="$emit('update:modelValue', $event)"
    title="快速测试"
    width="800px"
  >
    <el-form label-width="100px">
      <el-form-item label="环境">
        <EnvSelector v-model="environmentId" />
      </el-form-item>

      <el-form-item label="请求参数">
        <ParamsEditor v-model="testParams" type="query" />
      </el-form-item>

      <el-form-item label="请求头">
        <ParamsEditor v-model="testHeaders" type="headers" />
      </el-form-item>

      <el-form-item label="请求体">
        <JsonEditor v-model="testBody" height="200px" />
      </el-form-item>

      <el-form-item>
        <el-button type="primary" @click="handleSend" :loading="sending">
          发送请求
        </el-button>
      </el-form-item>
    </el-form>

    <!-- 响应结果 -->
    <el-card v-if="response" class="response-card">
      <template #header>
        <div class="response-header">
          <el-tag :type="response.success ? 'success' : 'danger'">
            {{ response.status_code }}
          </el-tag>
          <span class="response-time">{{ response.response_time_ms }}ms</span>
        </div>
      </template>

      <div class="response-body">
        <JsonEditor :model-value="response.body" :readonly="true" height="300px" />
      </div>
    </el-card>
  </el-dialog>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import EnvSelector from '@/components/common/EnvSelector.vue'
import ParamsEditor from '@/components/common/ParamsEditor.vue'
import JsonEditor from '@/components/common/JsonEditor.vue'
import type { Api } from '@/api/api'

interface Props {
  modelValue: boolean
  api?: Api | null
}

const props = defineProps<Props>()

const emit = defineEmits<{
  'update:modelValue': [value: boolean]
}>()

const environmentId = ref<number>()
const testParams = ref<[]>([])
const testHeaders = ref<Record<string, string>>({})
const testBody = ref<any>(null)
const sending = ref(false)
const response = ref<any>(null)

const handleSend = async () => {
  // TODO: 发送测试请求
  sending.value = true
  try {
    // 模拟请求
    await new Promise(resolve => setTimeout(resolve, 1000))
    response.value = {
      success: true,
      status_code: 200,
      response_time_ms: 123,
      body: { code: 0, message: 'success', data: {} },
    }
    ElMessage.success('请求成功')
  } catch (error) {
    ElMessage.error('请求失败')
  } finally {
    sending.value = false
  }
}
</script>

<style scoped>
.response-card {
  margin-top: 20px;
}

.response-header {
  display: flex;
  align-items: center;
  gap: 12px;
}

.response-time {
  font-size: 13px;
  color: var(--el-text-color-secondary);
}
</style>
