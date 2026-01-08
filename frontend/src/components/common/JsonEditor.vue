<!--
JSON编辑器组件
基于jsoneditor实现的JSON编辑器
-->
<template>
  <div ref="editorRef" class="json-editor" :style="{ height: height }"></div>
</template>

<script setup lang="ts">
import { ref, onMounted, watch, onBeforeUnmount } from 'vue'
import JSONEditor from 'jsoneditor'
import 'jsoneditor/dist/jsoneditor.min.css'

interface Props {
  modelValue: any
  height?: string
  readonly?: boolean
  modes?: ('tree' | 'code' | 'form' | 'text')[]
  mode?: 'tree' | 'code' | 'form' | 'text'
}

const props = withDefaults(defineProps<Props>(), {
  height: '400px',
  readonly: false,
  modes: () => ['tree', 'code'],
  mode: 'tree',
})

const emit = defineEmits<{
  'update:modelValue': [value: any]
}>()

const editorRef = ref<HTMLElement>()
let editor: JSONEditor | null = null

onMounted(() => {
  if (!editorRef.value) return

  const options = {
    mode: props.mode,
    modes: props.modes,
    readOnly: props.readonly,
    onChangeText: (text: string) => {
      try {
        const value = JSON.parse(text)
        emit('update:modelValue', value)
      } catch (e) {
        // JSON无效时不更新
      }
    },
  }

  editor = new JSONEditor(editorRef.value, options)
  editor.set(props.modelValue)
})

watch(
  () => props.modelValue,
  (newValue) => {
    if (editor && JSON.stringify(editor.get()) !== JSON.stringify(newValue)) {
      editor.set(newValue)
    }
  }
)

watch(
  () => props.mode,
  (newMode) => {
    if (editor) {
      editor.setMode(newMode)
    }
  }
)

onBeforeUnmount(() => {
  if (editor) {
    editor.destroy()
    editor = null
  }
})

defineExpose({
  format: () => {
    if (editor) {
      editor.format()
    }
  },
  compact: () => {
    if (editor) {
      editor.compact()
    }
  },
  get: () => {
    return editor?.get()
  },
  set: (value: any) => {
    if (editor) {
      editor.set(value)
    }
  },
})
</script>

<style scoped>
.json-editor {
  border: 1px solid var(--el-border-color);
  border-radius: 4px;
  overflow: hidden;
}

.json-editor :deep(.jsoneditor-tree) {
  font-size: 13px;
}

.json-editor :deep(.ace_editor) {
  font-size: 13px;
}
</style>
