<!--
报告详情页
用于展示测试执行的详细结果
-->
<template>
  <div class="report-detail">
    <el-page-header @back="handleBack">
      <template #content>
        <div class="header-content">
          <el-tag :type="getStatusTag(report?.status)" size="large">
            {{ getStatusText(report?.status) }}
          </el-tag>
          <span class="report-name">{{ report?.name }}</span>
        </div>
      </template>
      <template #extra>
        <el-space>
          <el-button @click="handleRefresh">刷新</el-button>
          <el-button type="primary" @click="handleExport">导出</el-button>
        </el-space>
    </el-page-header>

    <el-card class="statistics-card" v-loading="loading">
      <template #header>统计概览</template>
      <el-row :gutter="20">
        <el-col :span="6">
          <div class="stat-item">
            <div class="stat-label">总用例数</div>
            <div class="stat-value">{{ statistics?.total_cases || 0 }}</div>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="stat-item success">
            <div class="stat-label">通过数</div>
            <div class="stat-value">{{ statistics?.passed_cases || 0 }}</div>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="stat-item danger">
            <div class="stat-label">失败数</div>
            <div class="stat-value">{{ statistics?.failed_cases || 0 }}</div>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="stat-item">
            <div class="stat-label">通过率</div>
            <div class="stat-value">{{ statistics?.case_pass_rate || 0 }}%</div>
          </div>
        </el-col>
      </el-row>
      <el-row :gutter="20" style="margin-top: 20px">
        <el-col :span="8">
          <div class="stat-item">
            <div class="stat-label">总步骤数</div>
            <div class="stat-value">{{ statistics?.total_steps || 0 }}</div>
          </div>
        </el-col>
        <el-col :span="8">
          <div class="stat-item">
            <div class="stat-label">耗时</div>
            <div class="stat-value">{{ statistics?.duration_seconds || 0 }}s</div>
          </div>
        </el-col>
        <el-col :span="8">
          <div class="stat-item">
            <div class="stat-label">步骤通过率</div>
            <div class="stat-value">{{ statistics?.step_pass_rate || 0 }}%</div>
          </div>
        </el-col>
      </el-row>
    </el-card>

    <el-card class="results-card" v-loading="loading">
      <template #header>用例结果</template>

      <el-table :data="caseResults" stripe>
        <el-table-column prop="case_name" label="用例名称" width="200" />
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getStatusTag(row.status)">
              {{ getStatusText(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="passed_steps" label="通过步骤" width="100" />
        <el-table-column prop="failed_steps" label="失败步骤" width="100" />
        <el-table-column prop="duration_ms" label="耗时(ms)" width="120" />
        <el-table-column label="操作" width="100">
          <template #default="{ row }">
            <el-button text type="primary" @click="handleViewDetail(row)">
              查看详情
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getReport, getReportStatistics, type TestReport } from '@/api/report'

const route = useRoute()
const router = useRouter()

const reportId = Number(route.params.id)
const loading = ref(false)
const report = ref<TestReport | null>(null)
const statistics = ref<any>(null)
const caseResults = ref<any[]>([])

const getStatusTag = (status?: string) => {
  const tagMap: Record<string, string> = {
    passed: 'success',
    failed: 'danger',
    running: 'warning',
    stopped: 'info',
  }
  return tagMap[status || ''] || ''
}

const getStatusText = (status?: string) => {
  const textMap: Record<string, string> = {
    passed: '通过',
    failed: '失败',
    running: '执行中',
    stopped: '已停止',
    pending: '待执行',
  }
  return textMap[status || ''] || status
}

const loadReport = async () => {
  loading.value = true
  try {
    const [reportData, statsData] = await Promise.all([
      getReport(reportId),
      getReportStatistics(reportId),
    ])
    report.value = reportData
    statistics.value = statsData

    // TODO: 加载用例结果详情
    caseResults.value = []
  } finally {
    loading.value = false
  }
}

const handleBack = () => {
  router.back()
}

const handleRefresh = () => {
  loadReport()
}

const handleExport = () => {
  ElMessage.info('导出功能开发中')
}

const handleViewDetail = (row: any) => {
  ElMessage.info('详情功能开发中')
}

onMounted(() => {
  loadReport()
})
</script>

<style scoped>
.report-detail {
  padding: 20px;
}

.header-content {
  display: flex;
  align-items: center;
  gap: 12px;
}

.report-name {
  font-size: 18px;
  font-weight: 600;
}

.statistics-card,
.results-card {
  margin-top: 20px;
}

.stat-item {
  text-align: center;
  padding: 16px;
  background: var(--el-fill-color-light);
  border-radius: 4px;
}

.stat-label {
  font-size: 13px;
  color: var(--el-text-color-secondary);
  margin-bottom: 8px;
}

.stat-value {
  font-size: 24px;
  font-weight: 600;
}

.stat-item.success .stat-value {
  color: var(--el-color-success);
}

.stat-item.danger .stat-value {
  color: var(--el-color-danger);
}
</style>
