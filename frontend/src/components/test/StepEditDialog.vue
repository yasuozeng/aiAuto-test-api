<!--
步骤编辑对话框
-->
<template>
  <el-dialog
    :model-value="modelValue"
    @update:model-value="$emit('update:modelValue', $event)"
    :title="step ? '编辑步骤' : '添加步骤'"
    width="800px"
  >
    <el-form :model="formData" label-width="100px">
      <el-form-item label="步骤名称" required>
        <el-input v-model="formData.name" placeholder="请输入步骤名称" />
      </el-form-item>

      <el-form-item label="步骤类型">
        <el-select v-model="formData.step_type">
          <el-option label="API请求" value="api" />
          <el-option label="等待" value="wait" />
          <el-option label="条件" value="condition" />
        </el-select>
      </el-form-item>

      <template v-if="formData.step_type === 'api'">
        <el-form-item label="关联接口">
          <el-select v-model="formData.api_id" placeholder="选择接口" clearable>
            <el-option
              v-for="api in availableApis"
              :key="api.id"
              :label="api.name"
              :value="api.id"
            />
          </el-select>
        </el-form-item>

        <el-form-item label="请求配置">
          <JsonEditor v-model="formData.request_config" height="200px" />
        </el-form-item>
      </template>

      <el-form-item label="提取器">
        <ExtractEditor v-model="formData.extractors" />
      </el-form-item>

      <el-form-item label="断言">
        <AssertEditor v-model="formData.validators" />
      </el-form-item>

      <el-form-item label="其他配置">
        <el-checkbox v-model="formData.skip">跳过此步骤</el-checkbox>
        <el-input-number
          v-model="formData.think_time"
          :min="0"
          :step="100"
          placeholder="思考时间(ms)"
        />
      </el-form-item>
    </el-form>

    <template #footer>
      <el-button @click="$emit('update:modelValue', false)">取消</el-button>
      <el-button type="primary" @click="handleConfirm">确定</el-button>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue'
import JsonEditor from '@/components/common/JsonEditor.vue'
import ExtractEditor from './ExtractEditor.vue'
import AssertEditor from './AssertEditor.vue'
import type { TestStep, Api } from '@/api/api'

interface Props {
  modelValue: boolean
  step?: TestStep | null
  availableApis?: Api[]
}

const props = defineProps<Props>()

const emit = defineEmits<{
  'update:modelValue': [value: boolean]
  'confirm': [step: Partial<TestStep>]
}>()

const formData = ref<Partial<TestStep>>({
  name: '',
  step_order: 0,
  step_type: 'api',
  api_id: undefined,
  request_config: '{}',
  extractors: [],
  validators: [],
  skip: false,
  think_time: 0,
})

watch(
  () => props.step,
  (step) => {
    if (step) {
      formData.value = {
        name: step.name,
        step_order: step.step_order,
        step_type: step.step_type,
        api_id: step.api_id,
        request_config: step.request_config,
        extractors: JSON.parse(step.extractors || '[]'),
        validators: JSON.parse(step.validators || '[]'),
        skip: step.skip,
        think_time: step.think_time,
      }
    } else {
      formData.value = {
        name: '',
        step_order: 0,
        step_type: 'api',
        api_id: undefined,
        request_config: '{}',
        extractors: [],
        validators: [],
        skip: false,
        think_time: 0,
      }
    }
  }
)

const handleConfirm = () => {
  const step: Partial<TestStep> = {
    ...formData.value,
    request_config: JSON.stringify(formData.value.request_config || {}),
    extractors: JSON.stringify(formData.value.extractors || []),
    validators: JSON.stringify(formData.value.validators || []),
  }
  emit('confirm', step)
  emit('update:modelValue', false)
}
</script>
