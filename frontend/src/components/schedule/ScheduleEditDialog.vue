<!--
定时任务编辑对话框
-->
<template>
  <el-dialog
    :model-value="modelValue"
    @update:model-value="$emit('update:modelValue', $event)"
    :title="schedule ? '编辑任务' : '新建任务'"
    width="700px"
  >
    <el-form :model="form" label-width="120px">
      <el-form-item label="任务名称" required>
        <el-input v-model="form.name" placeholder="请输入任务名称" />
      </el-form-item>

      <el-form-item label="Cron表达式" required>
        <el-input
          v-model="form.cron_expression"
          placeholder="0 2 * * * (每天凌晨2点)"
        >
          <template #append>
            <el-button @click="handleValidateCron">验证</el-button>
          </template>
        </el-input>
        <div v-if="nextRunTimes.length > 0" class="next-runs">
          <div class="next-run-title">下次执行时间：</div>
          <div v-for="(time, index) in nextRunTimes" :key="index" class="next-run-item">
            {{ formatTime(time) }}
          </div>
        </div>
      </el-form-item>

      <el-form-item label="执行环境" required>
        <EnvSelector v-model="form.environment_id" />
      </el-form-item>

      <el-form-item label="选择用例" required>
        <el-select
          v-model="selectedCaseIds"
          multiple
          placeholder="选择要执行的用例"
          style="width: 100%"
        >
          <el-option
            v-for="testCase in availableCases"
            :key="testCase.id"
            :label="testCase.name"
            :value="testCase.id"
          />
        </el-select>
      </el-form-item>

      <el-form-item label="通知配置">
        <el-checkbox-group v-model="notificationTypes">
          <el-checkbox label="email">邮件通知</el-checkbox>
          <el-checkbox label="webhook">Webhook</el-checkbox>
          <el-checkbox label="dingtalk">钉钉</el-checkbox>
        </el-checkbox-group>
      </el-form-item>
    </el-form>

    <template #footer>
      <el-button @click="$emit('update:modelValue', false)">取消</el-button>
      <el-button type="primary" @click="handleConfirm">确定</el-button>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue'
import { ElMessage } from 'element-plus'
import EnvSelector from '@/components/common/EnvSelector.vue'
import { validateCron, type Schedule } from '@/api/schedule'
import { getTestCases } from '@/api/testCase'

interface Props {
  modelValue: boolean
  schedule?: Schedule | null
  projectId?: number
}

const props = defineProps<Props>()

const emit = defineEmits<{
  'update:modelValue': [value: boolean]
  'confirm': [schedule: any]
}>()

const form = ref({
  name: '',
  cron_expression: '',
  environment_id: undefined,
  case_ids: [],
  notification_config: {},
})

const selectedCaseIds = ref<number[]>([])
const availableCases = ref<any[]>([])
const nextRunTimes = ref<Date[]>([])
const notificationTypes = ref<string[]>([])

watch(
  () => props.schedule,
  (schedule) => {
    if (schedule) {
      form.value = {
        name: schedule.name,
        cron_expression: schedule.cron_expression,
        environment_id: schedule.environment_id || undefined,
        case_ids: JSON.parse(schedule.case_ids || '[]'),
        notification_config: JSON.parse(schedule.notification_config || '{}'),
      }
      selectedCaseIds.value = form.value.case_ids
    }
  }
)

watch(
  () => props.projectId,
  (projectId) => {
    if (projectId) {
      loadCases(projectId)
    }
  },
  { immediate: true }
)

const loadCases = async (projectId: number) => {
  try {
    const data = await getTestCases(projectId)
    availableCases.value = data.items
  } catch (error) {
    console.error('Failed to load cases:', error)
  }
}

const handleValidateCron = async () => {
  try {
    const data = await validateCron(form.value.cron_expression)
    if (data.valid) {
      ElMessage.success('Cron表达式有效')
      nextRunTimes.value = data.next_run_times.map((t: string) => new Date(t))
    } else {
      ElMessage.error(data.error || 'Cron表达式无效')
      nextRunTimes.value = []
    }
  } catch (error) {
    ElMessage.error('验证失败')
  }
}

const formatTime = (date: Date) => {
  return date.toLocaleString('zh-CN')
}

const handleConfirm = () => {
  if (!form.value.name) {
    ElMessage.warning('请输入任务名称')
    return
  }
  if (!form.value.cron_expression) {
    ElMessage.warning('请输入Cron表达式')
    return
  }
  if (selectedCaseIds.value.length === 0) {
    ElMessage.warning('请选择要执行的用例')
    return
  }

  const schedule = {
    ...form.value,
    case_ids: selectedCaseIds.value,
    notification_config: {
      types: notificationTypes.value,
    },
  }

  emit('confirm', schedule)
}
</script>

<style scoped>
.next-runs {
  margin-top: 8px;
  padding: 8px;
  background: var(--el-fill-color-light);
  border-radius: 4px;
}

.next-run-title {
  font-size: 12px;
  color: var(--el-text-color-secondary);
  margin-bottom: 4px;
}

.next-run-item {
  font-size: 13px;
  padding: 2px 0;
}
</style>
