<script setup>
import { ref, onMounted, computed } from 'vue'
import AdminIcon from '@/components/admin/AdminIcon.vue'
import { getDashboardStats } from '@/api/adminCatalog'
import { errorText } from '@/api/request'
const stats = ref(null); const loading = ref(true); const errorMsg = ref('')
const cards = computed(() => stats.value ? [
  { key: 'dishes', label: '菜品总数', value: stats.value.dishes, note: '含在售与已下架', cls: 'stat-icon-orange', icon: 'dish' },
  { key: 'categories', label: '分类总数', value: stats.value.categories, note: '含未分类菜品', cls: 'stat-icon-blue', icon: 'category' },
  { key: 'tags', label: '标签总数', value: stats.value.tags, note: '菜品可关联多个标签', cls: 'stat-icon-green', icon: 'category' },
  { key: 'orders', label: '订单总数', value: stats.value.orders, note: '含全部订单状态', cls: 'stat-icon-orange', icon: 'order' },
  { key: 'pending_orders', label: '待接单', value: stats.value.pending_orders, note: '需要管理员处理', cls: 'stat-icon-blue', icon: 'order' },
  { key: 'users', label: '用户总数', value: stats.value.users, note: '含管理员和普通用户', cls: 'stat-icon-purple', icon: 'user' }
] : [])
const quickLinks = [
  { to: '/admin/orders', label: '订单管理', desc: '查询全部订单，按状态规则接单、配送、完成或取消', icon: 'order' },
  { to: '/admin/dishes', label: '菜品管理', desc: '新增、编辑、上下架菜品并关联分类和标签', icon: 'dish' },
  { to: '/admin/categories', label: '分类管理', desc: '新增、改名、调整排序或删除分类', icon: 'category' },
  { to: '/admin/tags', label: '标签管理', desc: '新增、改名、删除标签并维护菜品关联', icon: 'category' },
  { to: '/admin/users', label: '用户管理', desc: '查看用户角色与启停账号（不可查看密码）', icon: 'user' }
]
async function load() { loading.value = true; errorMsg.value = ''; try { stats.value = await getDashboardStats() } catch (error) { errorMsg.value = errorText(error) } finally { loading.value = false } }
onMounted(load)
</script>
<template><div class="admin-dashboard">
  <section class="admin-welcome"><div><h2>数据总览</h2><p>欢迎使用外卖点餐系统后台。以下数字均由 Django 查询 SQLite 数据库实时返回，不是浏览器 Mock 数据。</p></div><span class="admin-welcome-tag">Django · 真实数据</span></section>
  <p v-if="errorMsg" class="admin-inline-error">⚠️ 统计数据加载失败：{{ errorMsg }} <button class="admin-btn-ghost btn-sm" @click="load">重试</button></p>
  <section class="stat-grid"><div v-for="card in cards" :key="card.key" class="stat-card"><div :class="['stat-icon', card.cls]"><AdminIcon :name="card.icon" /></div><div class="stat-body"><div class="stat-label">{{ card.label }}</div><div class="stat-value">{{ loading ? '…' : card.value }}</div><div class="stat-note">{{ card.note }}</div></div></div></section>
  <section class="quick-grid"><router-link v-for="item in quickLinks" :key="item.to" :to="item.to" class="quick-card"><div class="quick-icon"><AdminIcon :name="item.icon" /></div><div class="quick-body"><div class="quick-title">{{ item.label }}</div><div class="quick-desc">{{ item.desc }}</div></div><span class="quick-arrow">→</span></router-link></section>
  <p class="admin-tip">权限说明：管理员写操作必须携带 CSRF 凭证；普通用户调用后台 API 将得到 HTTP 403。本期未实现评论、运营、订单支付、日志和系统配置页面，不提供不可操作的占位入口。</p>
</div></template>
