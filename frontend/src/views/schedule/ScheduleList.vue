<!--
定时任务列表页
用于管理定时任务
-->
<template>
  <div class="schedule-list">
    <div class="toolbar">
      <el-button type="primary" @click="handleCreate">
        <el-icon><Plus /></el-icon>
        新建任务
      </el-button>
    </div>

    <el-card v-loading="loading">
      <el-table :data="schedules" stripe>
        <el-table-column prop="name" label="任务名称" width="200" />
        <el-table-column prop="cron_expression" label="Cron表达式" width="150" />
        <el-table-column label="下次执行" width="180">
          <template #default="{ row }">
            {{ formatTime(row.next_run_time) }}
          </template>
        </el-table-column>
        <el-table-column label="上次执行" width="180">
          <template #default="{ row }">
            {{ formatTime(row.last_run_time) }}
          </template>
        </el-table-column>
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-switch
              :model-value="row.is_enabled"
              @change="handleToggle(row)"
            />
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-space>
              <el-button text type="primary" @click="handleEdit(row)">
                编辑
              </el-button>
              <el-button text type="success" @click="handleExecuteNow(row)">
                立即执行
              </el-button>
              <el-button text type="danger" @click="handleDelete(row)">
                删除
              </el-button>
            </el-space>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 任务编辑对话框 -->
    <ScheduleEditDialog
      v-model="editDialogVisible"
      :schedule="currentSchedule"
      @confirm="handleSave"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import { getSchedules, toggleSchedule, deleteSchedule, type Schedule } from '@/api/schedule'
import ScheduleEditDialog from '@/components/schedule/ScheduleEditDialog.vue'

const loading = ref(false)
const schedules = ref<Schedule[]>([])
const editDialogVisible = ref(false)
const currentSchedule = ref<Schedule | null>(null)

const loadSchedules = async () => {
  loading.value = true
  try {
    const data = await getSchedules()
    schedules.value = data.items
  } finally {
    loading.value = false
  }
}

const formatTime = (time?: string) => {
  if (!time) return '-'
  return new Date(time).toLocaleString('zh-CN')
}

const handleCreate = () => {
  currentSchedule.value = null
  editDialogVisible.value = true
}

const handleEdit = (row: Schedule) => {
  currentSchedule.value = row
  editDialogVisible.value = true
}

const handleToggle = async (row: Schedule) => {
  try {
    await toggleSchedule(row.id, !row.is_enabled)
    ElMessage.success(row.is_enabled ? '已禁用' : '已启用')
    await loadSchedules()
  } catch (error) {
    ElMessage.error('操作失败')
  }
}

const handleExecuteNow = (row: Schedule) => {
  ElMessage.info('立即执行功能开发中')
}

const handleDelete = async (row: Schedule) => {
  try {
    await ElMessageBox.confirm('确定要删除这个定时任务吗？', '提示', {
      type: 'warning',
    })

    await deleteSchedule(row.id)
    ElMessage.success('删除成功')
    await loadSchedules()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

const handleSave = async () => {
  editDialogVisible.value = false
  await loadSchedules()
}

onMounted(() => {
  loadSchedules()
})
</script>

<style scoped>
.schedule-list {
  padding: 20px;
}

.toolbar {
  margin-bottom: 20px;
}
</style>
