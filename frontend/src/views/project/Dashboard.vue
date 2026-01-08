<template>
  <div class="dashboard">
    <!-- 统计卡片 -->
    <el-row :gutter="20" class="stats-row">
      <el-col :span="6">
        <el-card class="stat-card">
          <el-statistic title="项目总数" :value="stats.projectCount" />
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <el-statistic title="接口总数" :value="stats.apiCount" />
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <el-statistic title="用例总数" :value="stats.caseCount" />
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <el-statistic title="今日执行" :value="stats.todayExecutions" />
        </el-card>
      </el-col>
    </el-row>

    <!-- 欢迎卡片 -->
    <el-card class="welcome-card">
      <h2>欢迎使用 API 自动化测试平台</h2>
      <p>这是一个基于 Vue 3 + FastAPI 的接口自动化测试平台</p>

      <el-divider />

      <h3>快速开始</h3>
      <ul class="feature-list">
        <li>📁 创建项目并配置测试环境</li>
        <li>🔌 录入接口信息</li>
        <li>📝 编写测试用例</li>
        <li>▶️ 执行测试并查看报告</li>
      </ul>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'

// 统计数据
const stats = ref({
  projectCount: 0,
  apiCount: 0,
  caseCount: 0,
  todayExecutions: 0
})

onMounted(() => {
  // TODO: 从API获取统计数据
  stats.value = {
    projectCount: 3,
    apiCount: 28,
    caseCount: 45,
    todayExecutions: 12
  }
})
</script>

<style scoped>
.dashboard {
  max-width: 1400px;
  margin: 0 auto;
}

.stats-row {
  margin-bottom: 20px;
}

.stat-card {
  text-align: center;
}

.welcome-card {
  margin-top: 20px;
}

.welcome-card h2 {
  margin: 0 0 16px 0;
  color: #333;
}

.welcome-card p {
  color: #666;
  margin-bottom: 24px;
}

.welcome-card h3 {
  margin: 0 0 16px 0;
  color: #333;
}

.feature-list {
  list-style: none;
  padding: 0;
  margin: 0;
}

.feature-list li {
  padding: 8px 0;
  font-size: 16px;
  color: #555;
}
</style>
