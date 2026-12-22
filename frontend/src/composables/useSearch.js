/**
 * 全局菜品搜索关键词（模块级 reactive，供 TopNav 与 HomeView 共享）。
// 搜索词：首页输入时请求后端按菜品名称筛选。
 */
import { ref } from 'vue'

const keyword = ref('')

export function useSearch() {
  return { keyword }
}
