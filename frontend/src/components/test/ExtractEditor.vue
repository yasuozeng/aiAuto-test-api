<!--
提取器编辑器组件
用于从响应中提取变量
-->
<template>
  <div class="extract-editor">
    <el-button type="primary" size="small" @click="handleAdd">
      <el-icon><Plus /></el-icon>
      添加提取器
    </el-button>

    <div class="extract-list">
      <div
        v-for="(extract, index) in extracts"
        :key="index"
        class="extract-item"
      >
        <el-input
          :model-value="extract.variable_name"
          @change="handleNameChange(index, $event)"
          size="small"
          placeholder="变量名"
          style="width: 140px"
        />

        <el-select
          :model-value="extract.type"
          @change="handleTypeChange(index, $event)"
          size="small"
          style="width: 120px"
        >
          <el-option label="JSONPath" value="jsonpath" />
          <el-option label="正则表达式" value="regex" />
          <el-option label="响应头" value="header" />
        </el-select>

        <el-input
          v-if="extract.type === 'jsonpath' || extract.type === 'regex'"
          :model-value="extract.expression"
          @change="handleExpressionChange(index, $event)"
          size="small"
          :placeholder="extract.type === 'jsonpath' ? '$.data.id' : 'regex'"
          style="flex: 1"
        />

        <el-select
          v-if="extract.type === 'header'"
          :model-value="extract.header_name"
          @change="handleHeaderNameChange(index, $event)"
          size="small"
          placeholder="响应头"
          style="width: 140px"
        >
          <el-option label="Content-Type" value="Content-Type" />
          <el-option label="Set-Cookie" value="Set-Cookie" />
        </el-select>

        <el-button
          text
          type="danger"
          size="small"
          @click="handleDelete(index)"
        >
          <el-icon><Delete /></el-icon>
        </el-button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { Plus, Delete } from '@element-plus/icons-vue'

interface Extractor {
  variable_name: string
  type: 'jsonpath' | 'regex' | 'header'
  expression?: string
  header_name?: string
}

interface Props {
  extracts: Extractor[]
}

const props = defineProps<Props>()

const emit = defineEmits<{
  'update:extracts': [extracts: Extractor[]]
}>()

const handleAdd = () => {
  const newExtracts = [...props.extracts]
  newExtracts.push({
    variable_name: '',
    type: 'jsonpath',
    expression: '',
  })
  emit('update:extracts', newExtracts)
}

const handleDelete = (index: number) => {
  const newExtracts = [...props.extracts]
  newExtracts.splice(index, 1)
  emit('update:extracts', newExtracts)
}

const handleNameChange = (index: number, value: string) => {
  const newExtracts = [...props.extracts]
  newExtracts[index] = { ...newExtracts[index], variable_name: value }
  emit('update:extracts', newExtracts)
}

const handleTypeChange = (index: number, value: string) => {
  const newExtracts = [...props.extracts]
  newExtracts[index] = { ...newExtracts[index], type: value as any }
  emit('update:extracts', newExtracts)
}

const handleExpressionChange = (index: number, value: string) => {
  const newExtracts = [...props.extracts]
  newExtracts[index] = { ...newExtracts[index], expression: value }
  emit('update:extracts', newExtracts)
}

const handleHeaderNameChange = (index: number, value: string) => {
  const newExtracts = [...props.extracts]
  newExtracts[index] = { ...newExtracts[index], header_name: value }
  emit('update:extracts', newExtracts)
}
</script>

<style scoped>
.extract-editor {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.extract-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.extract-item {
  display: flex;
  gap: 8px;
  align-items: center;
  padding: 8px;
  border: 1px solid var(--el-border-color);
  border-radius: 4px;
}
</style>
