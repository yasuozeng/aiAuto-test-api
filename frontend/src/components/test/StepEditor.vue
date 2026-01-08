<!--
步骤编辑器组件
用于编辑测试用例的步骤，支持拖拽排序
-->
<template>
  <div class="step-editor">
    <div class="toolbar">
      <el-button type="primary" size="small" @click="handleAddStep">
        <el-icon><Plus /></el-icon>
        添加步骤
      </el-button>
      <el-button size="small" @click="handleSort">
        <el-icon><Sort /></el-icon>
        排序
      </el-button>
    </div>

    <el-empty v-if="steps.length === 0" description="暂无步骤，请添加" />

    <div v-else class="step-list">
      <div
        v-for="(step, index) in steps"
        :key="step.id"
        class="step-item"
        :class="{ 'step-skipped': step.skip }"
      >
        <div class="step-header">
          <div class="step-number">{{ index + 1 }}</div>
          <div class="step-info">
            <div class="step-name">{{ step.name }}</div>
            <div class="step-meta">
              <el-tag size="small" :type="getStepTypeTag(step.step_type)">
                {{ getStepTypeName(step.step_type) }}
              </el-tag>
              <span v-if="step.skip" class="skip-badge">跳过</span>
            </div>
          </div>
          <div class="step-actions">
            <el-button text size="small" @click="handleEdit(step)">
              <el-icon><Edit /></el-icon>
            </el-button>
            <el-button text size="small" @click="handleCopy(step)">
              <el-icon><CopyDocument /></el-icon>
            </el-button>
            <el-button text size="small" type="danger" @click="handleDelete(step)">
              <el-icon><Delete /></el-icon>
            </el-button>
          </div>
        </div>
      </div>
    </div>

    <!-- 步骤编辑对话框 -->
    <StepEditDialog
      v-model="editDialogVisible"
      :step="currentStep"
      @confirm="handleSaveStep"
    />
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { Plus, Sort, Edit, CopyDocument, Delete } from '@element-plus/icons-vue'
import type { TestStep } from '@/api/testCase'
import StepEditDialog from './StepEditDialog.vue'

interface Props {
  steps: TestStep[]
}

const props = defineProps<Props>()

const emit = defineEmits<{
  'update:steps': [steps: TestStep[]]
  'add': []
  'edit': [step: TestStep]
  'delete': [step: TestStep]
}>()

const editDialogVisible = ref(false)
const currentStep = ref<TestStep | null>(null)

const getStepTypeName = (type: string) => {
  const typeMap: Record<string, string> = {
    api: 'API请求',
    wait: '等待',
    condition: '条件',
    loop: '循环',
  }
  return typeMap[type] || type
}

const getStepTypeTag = (type: string) => {
  const tagMap: Record<string, string> = {
    api: '',
    wait: 'info',
    condition: 'warning',
    loop: 'success',
  }
  return tagMap[type] || ''
}

const handleAddStep = () => {
  currentStep.value = null
  editDialogVisible.value = true
}

const handleEdit = (step: TestStep) => {
  currentStep.value = step
  editDialogVisible.value = true
}

const handleCopy = (step: TestStep) => {
  emit('add')
  // TODO: 复制步骤逻辑
}

const handleDelete = (step: TestStep) => {
  emit('delete', step)
}

const handleSort = () => {
  // TODO: 打开排序对话框
}

const handleSaveStep = (step: TestStep) => {
  if (currentStep.value) {
    emit('edit', step)
  } else {
    emit('add')
  }
}
</script>

<style scoped>
.step-editor {
  border: 1px solid var(--el-border-color);
  border-radius: 4px;
  padding: 16px;
}

.toolbar {
  display: flex;
  gap: 8px;
  margin-bottom: 16px;
  padding-bottom: 16px;
  border-bottom: 1px solid var(--el-border-color);
}

.step-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.step-item {
  border: 1px solid var(--el-border-color);
  border-radius: 4px;
  padding: 12px;
  background: var(--el-bg-color);
  transition: all 0.3s;
}

.step-item:hover {
  border-color: var(--el-color-primary);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.step-item.step-skipped {
  opacity: 0.6;
}

.step-header {
  display: flex;
  align-items: center;
  gap: 12px;
}

.step-number {
  width: 28px;
  height: 28px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--el-color-primary);
  color: white;
  border-radius: 50%;
  font-weight: 600;
  font-size: 14px;
  flex-shrink: 0;
}

.step-info {
  flex: 1;
  min-width: 0;
}

.step-name {
  font-weight: 500;
  margin-bottom: 4px;
}

.step-meta {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12px;
}

.skip-badge {
  padding: 2px 6px;
  background: var(--el-color-warning);
  color: white;
  border-radius: 4px;
}

.step-actions {
  display: flex;
  gap: 4px;
  flex-shrink: 0;
}
</style>
