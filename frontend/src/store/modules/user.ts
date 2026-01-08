/**
 * 用户状态管理
 */
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { login as loginApi, logout as logoutApi, getCurrentUser } from '@/api/auth'

export interface User {
  id: number
  username: string
  email: string
  full_name: string
  is_active: boolean
  is_superuser: boolean
}

export const useUserStore = defineStore('user', () => {
  // 状态
  const token = ref<string>(localStorage.getItem('access_token') || '')
  const user = ref<User | null>(null)

  // 计算属性
  const isLogin = computed(() => !!token.value)
  const username = computed(() => user.value?.username || '')
  const isSuperuser = computed(() => user.value?.is_superuser || false)

  // 方法
  /**
   * 登录
   */
  const login = async (username: string, password: string) => {
    const data = await loginApi({ username, password })
    token.value = data.access_token
    user.value = data.user

    // 保存token到localStorage
    localStorage.setItem('access_token', data.access_token)

    return data
  }

  /**
   * 登出
   */
  const logout = async () => {
    try {
      await logoutApi()
    } catch (error) {
      console.error('Logout error:', error)
    } finally {
      // 清空状态
      token.value = ''
      user.value = null
      localStorage.removeItem('access_token')
    }
  }

  /**
   * 获取用户信息
   */
  const fetchUserInfo = async () => {
    try {
      const data = await getCurrentUser()
      user.value = data
      return data
    } catch (error) {
      // token可能失效，清空状态
      token.value = ''
      user.value = null
      localStorage.removeItem('access_token')
      throw error
    }
  }

  /**
   * 检查权限
   */
  const hasPermission = (permission: string) => {
    if (isSuperuser.value) {
      return true
    }
    // TODO: 实现基于角色的权限检查
    return false
  }

  return {
    // 状态
    token,
    user,
    // 计算属性
    isLogin,
    username,
    isSuperuser,
    // 方法
    login,
    logout,
    fetchUserInfo,
    hasPermission,
  }
})
