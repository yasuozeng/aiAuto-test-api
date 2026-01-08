<template>
  <el-card>
    <template #header>
      <div class="header">
        <h2>用例管理</h2>
        <div class="actions">
          <el-button type="primary" @click="handleCreateCase">
            新增用例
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
            placeholder="输入用例名称"
            @keyup.enter="handleSearch"
          />
        </el-form-item>
        <el-form-item label="类型">
          <el-select
            v-model="filters.type"
            placeholder="选择用例类型"
            clearable
            @change="handleFilterChange"
          >
            <el-option label="全部" value="" />
            <el-option label="普通用例" value="normal" />
            <el-option label="性能测试" value="performance" />
            <el-option label="安全测试" value="security" />
          </el-select>
        </el-form-item>
        <el-form-item label="优先级">
          <el-select
            v-model="filters.priority"
            placeholder="选择优先级"
            clearable
            @change="handleFilterChange"
          >
            <el-option label="全部" value="" />
            <el-option label="低" value="low" />
            <el-option label="中" value="medium" />
            <el-option label="高" value="high" />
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

    <!-- 用例列表 -->
    <el-table
      v-loading="loading"
      :data="cases"
      style="width: 100%"
      @selection-change="handleSelectionChange"
    >
      <el-table-column type="selection" width="55" />
      <el-table-column prop="name" label="用例名称" width="200" />
      <el-table-column prop="type" label="类型">
        <template #default="{ row }">
          <el-tag :type="getTypeTagType(row.type)">
            {{ getTypeText(row.type) }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="priority" label="优先级">
        <template #default="{ row }">
          <el-tag :type="getPriorityTagType(row.priority)">
            {{ getPriorityText(row.priority) }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="status" label="状态">
        <template #default="{ row }">
          <el-tag :type="getStatusTagType(row.status)">
            {{ getStatusText(row.status) }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="description" label="描述" />
      <el-table-column prop="total_steps" label="步骤数" />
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
            @click="handleExecute(row)"
          >
            执行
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
import { useCaseStore } from '@/store/modules/case'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import type { TestCase } from '@/api/testCase'

const route = useRoute()
const router = useRouter()
const caseStore = useCaseStore()

// 状态
const loading = ref(false)
const cases = ref<TestCase[]>([])
const selectedCases = ref<TestCase[]>([])
const projectId = ref(Number(route.params.projectId))

// 筛选和分页
const filters = ref({
  keyword: '',
  type: '',
  priority: '',
})

const pagination = ref({
  page: 1,
  pageSize: 20,
})

// 生命周期
onMounted(() => {
  fetchCases()
})

// 方法
const fetchCases = async () => {
  loading.value = true
  try {
    const data = await caseStore.fetchCases(projectId.value)
    cases.value = data.items
  } catch (error) {
    ElMessage.error('获取用例列表失败')
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  caseStore.setFilters(filters.value)
  caseStore.setPagination(1)
  fetchCases()
}

const handleFilterChange = () => {
  caseStore.setFilters(filters.value)
  caseStore.setPagination(1)
  fetchCases()
}

const handleReset = () => {
  filters.value = {
    keyword: '',
    type: '',
    priority: '',
  }
  caseStore.setFilters({})
  caseStore.setPagination(1)
  fetchCases()
}

const handleSizeChange = (pageSize: number) => {
  pagination.value.pageSize = pageSize
  caseStore.setPagination(pagination.value.page, pageSize)
  fetchCases()
}

const handleCurrentChange = (page: number) => {
  pagination.value.page = page
  caseStore.setPagination(page)
  fetchCases()
}

const handleSelectionChange = (selection: TestCase[]) => {
  selectedCases.value = selection
}

const handleCreateCase = () => {
  router.push({
    name: 'CaseEditor',
    params: { projectId: projectId.value, caseId: 'new' },
  })
}

const handleEdit = (testCase: TestCase) => {
  router.push({
    name: 'CaseEditor',
    params: { projectId: projectId.value, caseId: testCase.id },
  })
}

const handleExecute = (testCase: TestCase) => {
  ElMessage.info('执行功能开发中...')
}

const handleDelete = async (testCase: TestCase) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除用例"${testCase.name}"吗？`,
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning',
      }
    )

    // TODO: 调用删除API
    ElMessage.success('删除成功')
    fetchCases()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

// 辅助方法
const getTypeText = (type: string) => {
  const typeMap = {
    normal: '普通用例',
    performance: '性能测试',
    security: '安全测试',
  }
  return typeMap[type] || type
}

const getTypeTagType = (type: string) => {
  const typeMap = {
    normal: '',
    performance: 'warning',
    security: 'danger',
  }
  return typeMap[type] || ''
}

const getPriorityText = (priority: string) => {
  const priorityMap = {
    low: '低',
    medium: '中',
    high: '高',
  }
  return priorityMap[priority] || priority
}

const getPriorityTagType = (priority: string) => {
  const priorityMap = {
    low: 'info',
    medium: 'warning',
    high: 'danger',
  }
  return priorityMap[priority] || ''
}

const getStatusText = (status: string) => {
  const statusMap = {
    draft: '草稿',
    active: '激活',
    archived: '归档',
  }
  return statusMap[status] || status
}

const getStatusTagType = (status: string) => {
  const statusMap = {
    draft: 'info',
    active: 'success',
    archived: 'info',
  }
  return statusMap[status] || ''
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
