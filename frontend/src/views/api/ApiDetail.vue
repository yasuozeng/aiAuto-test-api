<!--
接口详情页
用于查看和编辑API接口
-->
<template>
  <div class="api-detail">
    <el-page-header @back="handleBack">
      <template #content>
        <div class="header-content">
          <el-tag :type="getMethodType(api?.method)" size="large">
            {{ api?.method }}
          </el-tag>
          <span class="api-name">{{ api?.name }}</span>
        </div>
      </template>
      <template #extra>
        <el-space>
          <el-button @click="handleBack">返回</el-button>
          <el-button type="primary" @click="handleSave">保存</el-button>
          <el-button type="success" @click="handleTest">测试</el-button>
        </el-space>
    </el-page-header>

    <el-card class="detail-card" v-loading="loading">
      <el-form :model="form" label-width="120px">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="接口名称" required>
              <el-input v-model="form.name" placeholder="请输入接口名称" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="请求方法" required>
              <el-select v-model="form.method">
                <el-option label="GET" value="GET" />
                <el-option label="POST" value="POST" />
                <el-option label="PUT" value="PUT" />
                <el-option label="DELETE" value="DELETE" />
                <el-option label="PATCH" value="PATCH" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>

        <el-form-item label="接口路径" required>
          <el-input v-model="form.path" placeholder="/api/path" />
        </el-form-item>

        <el-form-item label="接口描述">
          <el-input v-model="form.description" type="textarea" :rows="2" />
        </el-form-item>

        <el-divider>请求参数</el-divider>

        <el-form-item label="Query参数">
          <ParamsEditor v-model="form.request_params" type="query" />
        </el-form-item>

        <el-form-item label="请求头">
          <ParamsEditor v-model="form.request_headers" type="headers" />
        </el-form-item>

        <el-form-item label="请求体">
          <JsonEditor v-model="form.request_body" height="300px" />
        </el-form-item>

        <el-divider>响应</el-divider>

        <el-form-item label="响应示例">
          <JsonEditor v-model="form.response_example" height="300px" />
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 快速测试对话框 -->
    <ApiTestDialog v-model="testDialogVisible" :api="api" />
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getApi, updateApi, type Api } from '@/api/api'
import JsonEditor from '@/components/common/JsonEditor.vue'
import ParamsEditor from '@/components/common/ParamsEditor.vue'
import ApiTestDialog from '@/components/common/ApiTestDialog.vue'

const route = useRoute()
const router = useRouter()

const apiId = Number(route.params.id)
const loading = ref(false)
const api = ref<Api | null>(null)
const testDialogVisible = ref(false)

const form = ref<Partial<Api>>({
  name: '',
  path: '',
  method: 'GET',
  description: '',
  request_params: [],
  request_headers: {},
  request_body: null,
  response_example: null,
})

const getMethodType = (method?: string) => {
  const typeMap: Record<string, string> = {
    GET: 'success',
    POST: 'primary',
    PUT: 'warning',
    DELETE: 'danger',
    PATCH: 'info',
  }
  return typeMap[method || ''] || ''
}

const loadApi = async () => {
  loading.value = true
  try {
    const data = await getApi(apiId)
    api.value = data
    form.value = {
      ...data,
      request_params: JSON.parse(data.request_params || '[]'),
      request_headers: JSON.parse(data.request_headers || '{}'),
      request_body: JSON.parse(data.request_body || 'null'),
      response_example: JSON.parse(data.response_example || 'null'),
    }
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
    await updateApi(apiId, {
      ...form.value,
      request_params: form.value.request_params,
      request_headers: form.value.request_headers,
      request_body: form.value.request_body,
      response_example: form.value.response_example,
    })
    ElMessage.success('保存成功')
    await loadApi()
  } finally {
    loading.value = false
  }
}

const handleTest = () => {
  testDialogVisible.value = true
}

onMounted(() => {
  loadApi()
})
</script>

<style scoped>
.api-detail {
  padding: 20px;
}

.header-content {
  display: flex;
  align-items: center;
  gap: 12px;
}

.api-name {
  font-size: 18px;
  font-weight: 600;
}

.detail-card {
  margin-top: 20px;
}
</style>
