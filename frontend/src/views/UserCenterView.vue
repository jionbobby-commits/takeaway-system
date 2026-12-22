<script setup>
import { computed, ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getUser, logoutUser, getCurrentUser } from '@/api/userAuth'
import { listOrders } from '@/api/order'
import { errorText } from '@/api/request'
import { useCart } from '@/composables/useCart'
const router = useRouter(); const { totalCount } = useCart()
const user = computed(() => getUser()); const orderCount = ref('—'); const errorMsg = ref(''); const loggingOut = ref(false)
onMounted(async () => {
  try { await getCurrentUser(); const data = await listOrders({ page: 1, pageSize: 1 }); orderCount.value = data.total }
  catch (error) { if (error.status === 401) router.push({ path: '/login', query: { redirect: '/user' } }); else errorMsg.value = errorText(error) }
})
async function onLogout() { if (!window.confirm('确定退出登录吗？')) return; loggingOut.value = true; try { await logoutUser(); router.push('/login') } catch (error) { errorMsg.value = errorText(error) } finally { loggingOut.value = false } }
</script>
<template><div class="user-page"><main class="page-main">
  <div class="user-card"><div class="user-avatar">👤</div><div class="user-info"><h1>{{ user?.username || '未登录' }}</h1><p>账号：{{ user?.username }} · {{ user?.is_admin ? '管理员' : '普通用户' }}</p><span class="user-session-tag">Django Session 已验证 · Cookie 登录</span></div><button class="admin-btn-ghost" :disabled="loggingOut" @click="onLogout">{{ loggingOut ? '退出中…' : '退出登录' }}</button></div>
  <p v-if="errorMsg" class="login-error" role="alert">⚠️ {{ errorMsg }}</p>
  <div class="user-stats"><div class="user-stat-card" @click="router.push('/orders')"><div class="user-stat-num">{{ orderCount }}</div><div class="user-stat-label">我的订单</div></div><div class="user-stat-card" @click="router.push('/cart')"><div class="user-stat-num">{{ totalCount }}</div><div class="user-stat-label">购物车商品（本机）</div></div><div class="user-stat-card" @click="router.push('/')"><div class="user-stat-num">🍜</div><div class="user-stat-label">去点餐</div></div></div>
  <div class="user-menu"><router-link to="/orders" class="user-menu-item"><span>📋 我的订单</span><span class="user-menu-arrow">›</span></router-link><router-link to="/cart" class="user-menu-item"><span>🛒 购物车</span><span class="user-menu-arrow">›</span></router-link><router-link to="/" class="user-menu-item"><span>🏠 返回首页点餐</span><span class="user-menu-arrow">›</span></router-link></div>
  <p class="mock-note">当前仅实现账号、角色与订单；昵称、头像、手机号、地址簿、优惠券等资料管理尚未实现。页面只显示后端返回的安全字段，不保存密码。</p>
</main></div></template>
