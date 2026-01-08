<!--
用例编辑器
用于创建和编辑测试用例
-->
<template>
  <div class="case-editor">
    <el-page-header @back="handleBack">
      <template #content>
        {{ isEdit ? '编辑用例' : '新建用例' }}
      </template>
      <template #extra>
        <el-space>
          <el-button @click="handleBack">返回</el-button>
          <el-button type="primary" @click="handleSave">保存</el-button>
        </el-space>
    </el-page-header>

    <el-card class="editor-card" v-loading="loading">
      <el-form :model="form" label-width="120px">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="用例名称" required>
              <el-input v-model="form.name" placeholder="请输入用例名称" />
            </el-form-item>
          </el-col>
          <el-col :span="6">
            <el-form-item label="用例类型">
              <el-select v-model="form.case_type">
                <el-option label="普通用例" value="normal" />
                <el-option label="性能测试" value="performance" />
                <el-option label="安全测试" value="security" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="6">
            <el-form-item label="优先级">
              <el-select v-model="form.priority">
                <el-option label="低" value="low" />
                <el-option label="中" value="medium" />
                <el-option label="高" value="high" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>

        <el-form-item label="用例描述">
          <el-input v-model="form.description" type="textarea" :rows="3" />
        </el-form-item>

        <el-divider>测试步骤</el-divider>

        <StepEditor :steps="steps" @update:steps="handleStepsUpdate" />
      </el-form>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import {
  getTestCase,
  updateTestCase,
  createTestCase,
  type TestCase,
  type TestStep,
} from '@/api/testCase'
import StepEditor from '@/components/test/StepEditor.vue'

const route = useRoute()
const router = useRouter()

const caseId = route.params.id ? Number(route.params.id) : null
const isEdit = computed(() => !!caseId)

const loading = ref(false)
const form = ref<Partial<TestCase>>({
  name: '',
  description: '',
  case_type: 'normal',
  priority: 'medium',
  status: 'active',
})

const steps = ref<TestStep[]>([])

const loadCase = async () => {
  if (!caseId) return

  loading.value = true
  try {
    const data = await getTestCase(caseId)
    form.value = {
      name: data.name,
      description: data.description,
      case_type: data.case_type,
      priority: data.priority,
      status: data.status,
    }
    steps.value = data.steps || []
  } finally {
    loading.value = false
  }
}

const handleBack = () => {
  router.back()
}

const handleSave = async () => {
  loading.value = true
  try {
    if (isEdit.value && caseId) {
      await updateTestCase(caseId, form.value)
      ElMessage.success('更新成功')
    } else {
      await createTestCase({
        project_id: Number(route.query.projectId),
        ...form.value,
      } as any)
      ElMessage.success('创建成功')
    }
    router.back()
  } finally {
    loading.value = false
  }
}

const handleStepsUpdate = (newSteps: TestStep[]) => {
  steps.value = newSteps
}

onMounted(() => {
  loadCase()
})
</script>

<style scoped>
.case-editor {
  padding: 20px;
}

.editor-card {
  margin-top: 20px;
}
</style>
