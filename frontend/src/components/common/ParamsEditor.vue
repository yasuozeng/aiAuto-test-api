<!--
参数编辑器组件
用于编辑请求参数和请求头
-->
<template>
  <div class="params-editor">
    <div class="param-list">
      <div v-for="(param, index) in params" :key="index" class="param-item">
        <el-input
          v-model="param.name"
          placeholder="参数名"
          size="small"
          style="width: 140px"
        />
        <el-input
          v-model="param.value"
          placeholder="参数值"
          size="small"
          style="flex: 1"
        />
        <el-button
          text
          type="danger"
          size="small"
          @click="handleDelete(index)"
        >
          <el-icon><Delete /></el-icon>
        </el-button>
      </div>
    </div>
    <el-button size="small" @click="handleAdd">
      <el-icon><Plus /></el-icon>
      添加参数
    </el-button>
  </div>
</template>

<script setup lang="ts">
import { Plus, Delete } from '@element-plus/icons-vue'

interface Param {
  name: string
  value: string
}

interface Props {
  modelValue: Param[] | Record<string, string>
  type?: 'query' | 'headers'
}

const props = withDefaults(defineProps<Props>(), {
  type: 'query',
})

const emit = defineEmits<{
  'update:modelValue': [value: any]
}>()

// 根据 type 转换格式
const params = ref<Param[]>([])

if (props.type === 'headers' && Array.isArray(props.modelValue)) {
  // 如果是 headers 格式，需要转换为 Param[]
  // headers 可能是 Record<string, string>
} else {
  params.value = props.modelValue as Param[]
}

const handleAdd = () => {
  params.value.push({ name: '', value: '' })
  emitChange()
}

const handleDelete = (index: number) => {
  params.value.splice(index, 1)
  emitChange()
}

const emitChange = () => {
  if (props.type === 'headers') {
    // 转换为 Record<string, string>
    const headers: Record<string, string> = {}
    params.value.forEach(p => {
      if (p.name) headers[p.name] = p.value
    })
    emit('update:modelValue', headers)
  } else {
    emit('update:modelValue', params.value)
  }
}
</script>

<style scoped>
.params-editor {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.param-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.param-item {
  display: flex;
  gap: 8px;
  align-items: center;
}
</style>
