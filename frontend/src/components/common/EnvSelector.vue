<!--
环境选择器组件
用于选择测试执行环境
-->
<template>
  <el-select
    :model-value="modelValue"
    @change="handleChange"
    placeholder="选择环境"
    clearable
    :loading="loading"
  >
    <el-option
      v-for="env in environments"
      :key="env.id"
      :label="env.name"
      :value="env.id"
    >
      <div class="env-option">
        <span class="env-name">{{ env.name }}</span>
        <span class="env-url">{{ env.base_url }}</span>
        <el-tag v-if="env.is_default" type="success" size="small">默认</el-tag>
      </div>
    </el-option>
  </el-select>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { getEnvironments, type Environment } from '@/api/project'

interface Props {
  modelValue?: number
  projectId?: number
}

const props = defineProps<Props>()

const emit = defineEmits<{
  'update:modelValue': [value: number]
}>()

const loading = ref(false)
const environments = ref<Environment[]>([])

const loadEnvironments = async () => {
  if (!props.projectId) return

  loading.value = true
  try {
    const data = await getEnvironments(props.projectId)
    environments.value = data
  } finally {
    loading.value = false
  }
}

const handleChange = (value: number) => {
  emit('update:modelValue', value)
}

onMounted(() => {
  loadEnvironments()
})
</script>

<style scoped>
.env-option {
  display: flex;
  align-items: center;
  gap: 8px;
  width: 100%;
}

.env-name {
  font-weight: 500;
}

.env-url {
  flex: 1;
  font-size: 12px;
  color: var(--el-text-color-secondary);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
</style>
