/**
 * Pinia Store入口文件
 */
import { createPinia } from 'pinia'

const pinia = createPinia()

export default pinia

// 导出所有store
export * from './modules/user'
export * from './modules/project'
