<script setup>
import { ref, watch, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { listOrders, ORDER_STATUS_OPTIONS, statusInfo } from '@/api/order'
import { errorText } from '@/api/request'
const route = useRoute(); const router = useRouter()
const orders = ref([]); const total = ref(0); const page = ref(1); const pageSize = 10
const loading = ref(true); const errorMsg = ref(''); const status = ref('')
function formatTime(value) { if (!value) return '—'; const date = new Date(value); return Number.isNaN(date.getTime()) ? value : date.toLocaleString('zh-CN', { hour12: false }) }
async function load() {
  loading.value = true; errorMsg.value = ''
  try { const data = await listOrders({ page: page.value, pageSize, status: status.value || undefined }); orders.value = data.list; total.value = data.total }
  catch (error) { errorMsg.value = errorText(error) }
  finally { loading.value = false }
}
function changePage(next) { if (next < 1 || (next - 1) * pageSize >= total.value) return; page.value = next; load() }
function goDetail(id) { router.push({ name: 'order-detail', params: { id } }) }
watch(status, () => { page.value = 1; load() })
onMounted(load)
</script>
<template><div class="order-page"><main class="page-main">
  <div class="page-head"><h1>📋 我的订单</h1><span class="page-sub">只显示当前登录账号的订单 · 共 {{ total }} 单</span></div>
  <div v-if="route.query.created === '1'" class="order-created-banner" role="status">✅ 下单成功！订单已保存到 Django，金额和商品价格快照以后端返回为准。</div>
  <div v-if="loading" class="state-tip">订单加载中…</div>
  <div v-else-if="errorMsg" class="state-tip error">订单加载失败：{{ errorMsg }} <button class="admin-btn-ghost btn-sm" @click="load">重试</button></div>
  <div v-else-if="orders.length === 0" class="cart-empty"><div class="cart-empty-emoji">📦</div><p>暂无订单，去下单品尝美味吧～</p><button class="admin-btn-primary" @click="router.push('/')">去首页点餐</button></div>
  <div v-else class="order-list"><article v-for="order in orders" :key="order.id" class="order-card" @click="goDetail(order.id)">
    <div class="order-card-head"><span class="order-no">订单号：{{ order.orderNo }}</span><span :class="['order-status', statusInfo(order.status).className]">{{ statusInfo(order.status).label }}</span><span class="order-time">{{ formatTime(order.createdAt) }}</span></div>
    <div class="order-card-body"><div class="order-items-preview"><span v-for="item in order.items" :key="item.id" class="order-item-chip">{{ item.emoji }} {{ item.name }} ×{{ item.quantity }}</span></div><div class="order-card-total">合计 <strong>¥{{ order.totalPrice }}</strong></div></div>
    <div class="order-card-foot"><span class="order-address">📍 {{ order.address }}</span><button class="admin-btn-ghost btn-sm" @click.stop="goDetail(order.id)">查看详情</button></div>
  </article></div>
  <div v-if="total > pageSize" class="sort-bar" style="justify-content:center; margin-top:24px"><button :disabled="page <= 1" @click="changePage(page - 1)">上一页</button><span class="state-tip" style="padding:8px">第 {{ page }} / {{ Math.ceil(total / pageSize) }} 页</span><button :disabled="page * pageSize >= total" @click="changePage(page + 1)">下一页</button></div>
</main></div></template>
