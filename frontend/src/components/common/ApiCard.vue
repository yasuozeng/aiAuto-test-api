<!--
接口卡片组件
用于显示接口的基本信息和快捷操作
-->
<template>
  <el-card class="api-card" :class="`method-${api.method.toLowerCase()}`" shadow="hover">
    <template #header>
      <div class="card-header">
        <div class="method-tag">
          <el-tag :type="getMethodType(api.method)" size="small">
            {{ api.method }}
          </el-tag>
        </div>
        <div class="api-name">{{ api.name }}</div>
        <el-dropdown trigger="click" @command="handleCommand">
          <span class="el-dropdown-link">
            <el-icon><MoreFilled /></el-icon>
          </span>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item command="edit">编辑</el-dropdown-item>
              <el-dropdown-item command="test">测试</el-dropdown-item>
              <el-dropdown-item command="copy">复制</el-dropdown-item>
              <el-dropdown-item command="delete" divided>删除</el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </div>
    </template>

    <div class="card-body">
      <div class="api-path">{{ api.path }}</div>
      <div v-if="api.description" class="api-description">
        {{ api.description }}
      </div>
    </div>

    <template #footer>
      <div class="card-footer">
        <span class="update-time">
          <el-icon><Clock /></el-icon>
          {{ formatTime(api.updated_at) }}
        </span>
      </div>
    </template>
  </el-card>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { MoreFilled, Clock } from '@element-plus/icons-vue'
import type { Api } from '@/api/api'

interface Props {
  api: Api
}

const props = defineProps<Props>()

const emit = defineEmits<{
  edit: [api: Api]
  test: [api: Api]
  copy: [api: Api]
  delete: [api: Api]
}>()

const getMethodType = (method: string) => {
  const typeMap: Record<string, string> = {
    GET: 'success',
    POST: 'primary',
    PUT: 'warning',
    DELETE: 'danger',
    PATCH: 'info',
  }
  return typeMap[method.toUpperCase()] || 'info'
}

const formatTime = (time: string) => {
  const date = new Date(time)
  const now = new Date()
  const diff = now.getTime() - date.getTime()
  const minutes = Math.floor(diff / 60000)
  const hours = Math.floor(minutes / 60)
  const days = Math.floor(hours / 24)

  if (days > 0) return `${days}天前`
  if (hours > 0) return `${hours}小时前`
  if (minutes > 0) return `${minutes}分钟前`
  return '刚刚'
}

const handleCommand = (command: string) => {
  emit(command as any, props.api)
}
</script>

<style scoped>
.api-card {
  cursor: pointer;
  transition: all 0.3s;
}

.api-card:hover {
  transform: translateY(-2px);
}

.card-header {
  display: flex;
  align-items: center;
  gap: 8px;
}

.method-tag {
  flex-shrink: 0;
}

.api-name {
  flex: 1;
  font-weight: 600;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.el-dropdown-link {
  cursor: pointer;
  color: var(--el-text-color-secondary);
}

.card-body {
  padding: 8px 0;
}

.api-path {
  font-family: 'Monaco', 'Menlo', monospace;
  font-size: 13px;
  color: var(--el-color-primary);
  margin-bottom: 8px;
  word-break: break-all;
}

.api-description {
  font-size: 13px;
  color: var(--el-text-color-secondary);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.card-footer {
  display: flex;
  justify-content: flex-end;
}

.update-time {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 12px;
  color: var(--el-text-color-placeholder);
}

/* 方法样式 */
.method-get .api-path {
  color: var(--el-color-success);
}

.method-post .api-path {
  color: var(--el-color-primary);
}

.method-put .api-path {
  color: var(--el-color-warning);
}

.method-delete .api-path {
  color: var(--el-color-danger);
}

.method-patch .api-path {
  color: var(--el-color-info);
}
</style>
