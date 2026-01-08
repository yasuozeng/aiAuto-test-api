/**
 * 项目状态管理
 */
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { getProjects, type Project } from '@/api/project'

export const useProjectStore = defineStore('project', () => {
  // 状态
  const projects = ref<Project[]>([])
  const currentProject = ref<Project | null>(null)
  const loading = ref(false)
  const total = ref(0)

  // 计算属性
  const hasProjects = computed(() => projects.value.length > 0)

  // 方法
  /**
   * 获取项目列表
   */
  const fetchProjects = async (params?: { skip?: number; limit?: number }) => {
    loading.value = true
    try {
      const data = await getProjects(params)
      projects.value = data.items
      total.value = data.total
      return data
    } finally {
      loading.value = false
    }
  }

  /**
   * 选择项目
   */
  const selectProject = (project: Project) => {
    currentProject.value = project
    // 保存到localStorage
    localStorage.setItem('current_project_id', String(project.id))
  }

  /**
   * 清空当前项目
   */
  const clearCurrentProject = () => {
    currentProject.value = null
    localStorage.removeItem('current_project_id')
  }

  /**
   * 根据ID获取项目
   */
  const getProjectById = (id: number) => {
    return projects.value.find(p => p.id === id)
  }

  return {
    // 状态
    projects,
    currentProject,
    loading,
    total,
    // 计算属性
    hasProjects,
    // 方法
    fetchProjects,
    selectProject,
    clearCurrentProject,
    getProjectById,
  }
})
