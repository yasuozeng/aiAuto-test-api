/**
 * Vue Router路由配置
 */
import { createRouter, createWebHistory, RouteRecordRaw } from 'vue-router'

const routes: RouteRecordRaw[] = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/auth/Login.vue'),
    meta: { title: '登录' }
  },
  {
    path: '/',
    name: 'Layout',
    component: () => import('@/views/layout/Layout.vue'),
    redirect: '/dashboard',
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/project/Dashboard.vue'),
        meta: { title: '仪表盘', requiresAuth: true }
      },
      {
        path: 'projects',
        name: 'ProjectList',
        component: () => import('@/views/project/ProjectList.vue'),
        meta: { title: '项目管理', requiresAuth: true }
      },
      {
        path: 'apis',
        name: 'ApiList',
        component: () => import('@/views/api/ApiList.vue'),
        meta: { title: '接口管理', requiresAuth: true }
      },
      {
        path: 'apis/:apiId',
        name: 'ApiDetail',
        component: () => import('@/views/api/ApiDetail.vue'),
        meta: { title: '接口详情', requiresAuth: true }
      },
      {
        path: 'test-cases',
        name: 'TestCaseList',
        component: () => import('@/views/testCase/CaseList.vue'),
        meta: { title: '用例管理', requiresAuth: true }
      },
      {
        path: 'test-cases/:caseId',
        name: 'CaseEditor',
        component: () => import('@/views/testCase/CaseEditor.vue'),
        meta: { title: '用例编辑', requiresAuth: true }
      },
      {
        path: 'executions',
        name: 'TestExecution',
        component: () => import('@/views/execution/ExecutePanel.vue'),
        meta: { title: '测试执行', requiresAuth: true }
      },
      {
        path: 'reports',
        name: 'ReportList',
        component: () => import('@/views/report/ReportList.vue'),
        meta: { title: '测试报告', requiresAuth: true }
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 路由守卫
router.beforeEach((to, from, next) => {
  // 设置页面标题
  document.title = `${to.meta.title || 'API自动化测试平台'} - API自动化测试平台`

  // 检查是否需要登录
  const token = localStorage.getItem('access_token')
  if (to.meta.requiresAuth && !token) {
    next('/login')
  } else if (to.path === '/login' && token) {
    next('/')
  } else {
    next()
  }
})

export default router
