<template>
  <el-card>
    <template #header>
      <div class="header">
        <h2>接口管理</h2>
        <div class="actions">
          <el-button type="primary" @click="handleCreateApi">
            新增接口
          </el-button>
        </div>
      </div>
    </template>

    <!-- 搜索和筛选 -->
    <div class="filter-section">
      <el-form :inline="true">
        <el-form-item label="关键词">
          <el-input
            v-model="filters.keyword"
            placeholder="输入接口名称或路径"
            @keyup.enter="handleSearch"
          />
        </el-form-item>
        <el-form-item label="方法">
          <el-select
            v-model="filters.method"
            placeholder="选择请求方法"
            clearable
            @change="handleFilterChange"
          >
            <el-option label="全部" value="" />
            <el-option label="GET" value="GET" />
            <el-option label="POST" value="POST" />
            <el-option label="PUT" value="PUT" />
            <el-option label="DELETE" value="DELETE" />
            <el-option label="PATCH" value="PATCH" />
            <el-option label="OPTIONS" value="OPTIONS" />
            <el-option label="HEAD" value="HEAD" />
            <el-option label="TRACE" value="TRACE" />
            <el-option label="CONNECT" value="CONNECT" />
          </el-select>
        </el-form-item>
        <el-form-item label="文件夹">
          <el-select
            v-model="filters.folder_id"
            placeholder="选择文件夹"
            clearable
            @change="handleFilterChange"
          >
            <el-option label="全部" value="" />
            <el-option label="未分类" value="0" />
            <!-- TODO: 动态加载文件夹选项 -->
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">
            搜索
          </el-button>
          <el-button @click="handleReset">
            重置
          </el-button>
        </el-form-item>
      </el-form>
    </div>

    <!-- 接口列表 -->
    <el-table
      v-loading="loading"
      :data="apis"
      style="width: 100%"
      @selection-change="handleSelectionChange"
    >
      <el-table-column type="selection" width="55" />
      <el-table-column prop="name" label="接口名称" width="200" />
      <el-table-column prop="method" label="方法">
        <template #default="{ row }">
          <el-tag :type="getMethodTagType(row.method)">
            {{ row.method }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="path" label="路径" />
      <el-table-column prop="description" label="描述" />
      <el-table-column prop="created_at" label="创建时间" />
      <el-table-column label="操作" width="180">
        <template #default="{ row }">
          <el-button
            type="primary"
            size="small"
            @click="handleEdit(row)"
          >
            编辑
          </el-button>
          <el-button
            type="success"
            size="small"
            @click="handleTest(row)"
          >
            测试
          </el-button>
          <el-button
            type="danger"
            size="small"
            @click="handleDelete(row)"
          >
            删除
          </el-button>
        </template>
      </el-table-column>
    </el-table>

    <!-- 分页 -->
    <div class="pagination">
      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.pageSize"
        :total="total"
        :page-sizes="[10, 20, 50, 100]"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="handleSizeChange"
        @current-change="handleCurrentChange"
      />
    </div>
  </el-card>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useApiStore } from '@/store/modules/api'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import type { Api } from '@/api/api'

const route = useRoute()
const router = useRouter()
const apiStore = useApiStore()

// 状态
const loading = ref(false)
const apis = ref<Api[]>([])
const selectedApis = ref<Api[]>([])
const projectId = ref(Number(route.params.projectId))

// 筛选和分页
const filters = ref({
  keyword: '',
  method: '',
  folder_id: '',
})

const pagination = ref({
  page: 1,
  pageSize: 20,
})

// 生命周期
onMounted(() => {
  fetchApis()
})

// 方法
const fetchApis = async () => {
  loading.value = true
  try {
    const data = await apiStore.fetchApis(projectId.value)
    apis.value = data.items
  } catch (error) {
    ElMessage.error('获取接口列表失败')
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  apiStore.setFilters(filters.value)
  apiStore.setPagination(1)
  fetchApis()
}

const handleFilterChange = () => {
  apiStore.setFilters(filters.value)
  apiStore.setPagination(1)
  fetchApis()
}

const handleReset = () => {
  filters.value = {
    keyword: '',
    method: '',
    folder_id: '',
  }
  apiStore.setFilters({})
  apiStore.setPagination(1)
  fetchApis()
}

const handleSizeChange = (pageSize: number) => {
  pagination.value.pageSize = pageSize
  apiStore.setPagination(pagination.value.page, pageSize)
  fetchApis()
}

const handleCurrentChange = (page: number) => {
  pagination.value.page = page
  apiStore.setPagination(page)
  fetchApis()
}

const handleSelectionChange = (selection: Api[]) => {
  selectedApis.value = selection
}

const handleCreateApi = () => {
  router.push({
    name: 'ApiDetail',
    params: { projectId: projectId.value, apiId: 'new' },
  })
}

const handleEdit = (api: Api) => {
  router.push({
    name: 'ApiDetail',
    params: { projectId: projectId.value, apiId: api.id },
  })
}

const handleTest = (api: Api) => {
  ElMessage.info('测试功能开发中...')
}

const handleDelete = async (api: Api) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除接口"${api.name}"吗？`,
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning',
      }
    )

    // TODO: 调用删除API
    ElMessage.success('删除成功')
    fetchApis()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

// 辅助方法
const getMethodTagType = (method: string) => {
  const methodMap = {
    GET: 'success',
    POST: 'warning',
    PUT: 'info',
    DELETE: 'danger',
    PATCH: 'info',
    OPTIONS: 'info',
    HEAD: 'info',
    TRACE: 'info',
    CONNECT: 'info',
  }
  return methodMap[method] || ''
}
</script>

<style scoped>
.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.filter-section {
  margin-bottom: 20px;
}

.pagination {
  margin-top: 20px;
  text-align: right;
}
</style>
