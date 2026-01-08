<!--
断言编辑器组件
用于配置测试断言规则
-->
<template>
  <div class="assert-editor">
    <el-button type="primary" size="small" @click="handleAdd">
      <el-icon><Plus /></el-icon>
      添加断言
    </el-button>

    <div class="assert-list">
      <div
        v-for="(assert, index) in assertions"
        :key="index"
        class="assert-item"
      >
        <div class="assert-content">
          <el-select
            :model-value="assert.type"
            @change="handleTypeChange(index, $event)"
            size="small"
            style="width: 120px"
          >
            <el-option label="状态码" value="status_code" />
            <el-option label="响应体" value="body" />
            <el-option label="响应头" value="header" />
          </el-select>

          <el-select
            :model-value="assert.operator"
            @change="handleOperatorChange(index, $event)"
            size="small"
            style="width: 140px"
          >
            <el-option label="等于" value="equals" />
            <el-option label="不等于" value="not_equals" />
            <el-option label="包含" value="contains" />
            <el-option label="不包含" value="not_contains" />
            <el-option label="大于" value="greater_than" />
            <el-option label="小于" value="less_than" />
          </el-select>

          <el-input
            :model-value="assert.expected"
            @change="handleExpectedChange(index, $event)"
            size="small"
            placeholder="期望值"
            style="flex: 1"
          />

          <el-button
            text
            type="danger"
            size="small"
            @click="handleDelete(index)"
          >
            <el-icon><Delete /></el-icon>
          </el-button>
        </div>

        <!-- 高级配置 -->
        <div v-if="assert.type === 'body' || assert.type === 'header'" class="assert-advanced">
          <el-input
            :model-value="assert.json_path"
            @change="handleJsonPathChange(index, $event)"
            size="small"
            placeholder="JSONPath表达式，如：$.data.id"
            style="flex: 1"
          />

          <el-select
            :model-value="assert.header_name"
            @change="handleHeaderNameChange(index, $event)"
            size="small"
            placeholder="响应头名称"
            style="width: 140px"
            v-if="assert.type === 'header'"
          >
            <el-option label="Content-Type" value="Content-Type" />
            <el-option label="Authorization" value="Authorization" />
          </el-select>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { Plus, Delete } from '@element-plus/icons-vue'

interface Assertion {
  type: 'status_code' | 'body' | 'header'
  operator: string
  expected: any
  json_path?: string
  header_name?: string
}

interface Props {
  assertions: Assertion[]
}

const props = defineProps<Props>()

const emit = defineEmits<{
  'update:assertions': [assertions: Assertion[]]
}>()

const handleAdd = () => {
  const newAssertions = [...props.assertions]
  newAssertions.push({
    type: 'status_code',
    operator: 'equals',
    expected: 200,
  })
  emit('update:assertions', newAssertions)
}

const handleDelete = (index: number) => {
  const newAssertions = [...props.assertions]
  newAssertions.splice(index, 1)
  emit('update:assertions', newAssertions)
}

const handleTypeChange = (index: number, value: string) => {
  const newAssertions = [...props.assertions]
  newAssertions[index] = { ...newAssertions[index], type: value as any }
  emit('update:assertions', newAssertions)
}

const handleOperatorChange = (index: number, value: string) => {
  const newAssertions = [...props.assertions]
  newAssertions[index] = { ...newAssertions[index], operator: value }
  emit('update:assertions', newAssertions)
}

const handleExpectedChange = (index: number, value: any) => {
  const newAssertions = [...props.assertions]
  newAssertions[index] = { ...newAssertions[index], expected: value }
  emit('update:assertions', newAssertions)
}

const handleJsonPathChange = (index: number, value: string) => {
  const newAssertions = [...props.assertions]
  newAssertions[index] = { ...newAssertions[index], json_path: value }
  emit('update:assertions', newAssertions)
}

const handleHeaderNameChange = (index: number, value: string) => {
  const newAssertions = [...props.assertions]
  newAssertions[index] = { ...newAssertions[index], header_name: value }
  emit('update:assertions', newAssertions)
}
</script>

<style scoped>
.assert-editor {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.assert-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.assert-item {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 12px;
  border: 1px solid var(--el-border-color);
  border-radius: 4px;
}

.assert-content {
  display: flex;
  gap: 8px;
  align-items: center;
}

.assert-advanced {
  display: flex;
  gap: 8px;
  padding-left: 372px;
}
</style>
