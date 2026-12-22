<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getOrder, cancelOrder, confirmOrder, statusInfo } from '@/api/order'
import { errorText } from '@/api/request'
const route = useRoute(); const router = useRouter()
const order = ref(null); const loading = ref(true); const errorMsg = ref(''); const actionError = ref(''); const notice = ref(''); const notFound = ref(false); const busy = ref(false)
const canCancel = computed(() => order.value?.status === 'pending')
const canConfirm = computed(() => order.value?.status === 'delivering')
function formatTime(value) { if (!value) return '—'; const date = new Date(value); return Number.isNaN(date.getTime()) ? value : date.toLocaleString('zh-CN', { hour12: false }) }
async function load() {
  loading.value = true; errorMsg.value = ''; notFound.value = false
  try { order.value = await getOrder(route.params.id) }
  catch (error) { if (error.status === 404) notFound.value = true; else errorMsg.value = errorText(error) }
  finally { loading.value = false }
}
async function act(type) {
  actionError.value = ''; notice.value = ''
  const prompt = type === 'cancel' ? '确定取消这笔待接单的订单吗？' : '确认已经收到餐品吗？'
  if (!window.confirm(prompt)) return
  busy.value = true
  try {
    order.value = type === 'cancel' ? await cancelOrder(order.value.id) : await confirmOrder(order.value.id)
    notice.value = type === 'cancel' ? '订单已取消' : '已确认收货，订单已完成'
    // The creation banner reflects only the initial landing after checkout; after an action show the new state without stale wording.
    if (route.query.created) await router.replace({ path: route.path })
  }
  catch (error) { actionError.value = errorText(error); await load().catch(() => {}) }
  finally { busy.value = false }
}
watch(() => route.params.id, load); onMounted(load)
</script>
<template><div class="order-detail-page"><main class="page-main">
  <div class="detail-crumb"><button class="crumb-btn" @click="router.push('/orders')">订单中心</button><span class="crumb-sep">/</span><span class="crumb-current">订单详情</span></div>
  <div v-if="loading" class="state-tip">订单详情加载中…</div>
  <div v-else-if="notFound" class="state-tip"><div class="state-emoji">😵</div><p>订单不存在，或不属于当前账号</p><div class="error-actions"><button class="admin-btn-primary" @click="router.push('/orders')">返回订单中心</button><button class="ghost-btn" @click="router.push('/')">返回首页</button></div></div>
  <div v-else-if="errorMsg" class="state-tip error"><p>订单加载失败：{{ errorMsg }}</p><div class="error-actions"><button class="admin-btn-primary" @click="load">重试</button><button class="ghost-btn" @click="router.push('/orders')">返回订单中心</button></div></div>
  <div v-else-if="order" class="order-detail-card">
    <div v-if="route.query.created === '1'" class="order-created-banner" role="status">✅ 下单成功！订单号 {{ order.orderNo }}，当前状态：{{ statusInfo(order.status).label }}。</div>
    <div class="order-detail-head"><div><h1>订单详情</h1><p class="order-no">订单号：{{ order.orderNo }}</p><p class="order-time">下单时间：{{ formatTime(order.createdAt) }}</p></div><span :class="['order-status', statusInfo(order.status).className]">{{ statusInfo(order.status).label }}</span></div>
    <p class="order-time">{{ statusInfo(order.status).hint }}</p>
    <div v-if="notice" class="login-success" role="status">✅ {{ notice }}</div><div v-if="actionError" class="login-error" role="alert">⚠️ {{ actionError }}</div>
    <div v-if="canCancel || canConfirm" class="order-detail-actions"><button v-if="canCancel" class="admin-btn-ghost" :disabled="busy" @click="act('cancel')">{{ busy ? '处理中…' : '取消订单' }}</button><button v-if="canConfirm" class="admin-btn-primary" :disabled="busy" @click="act('confirm')">{{ busy ? '处理中…' : '确认收货' }}</button></div>
    <section class="order-section"><h2>收货信息</h2><p>👤 收货人：{{ order.recipient }}</p><p>📞 联系电话：{{ order.phone }}</p><p>📍 收货地址：{{ order.address }}</p><p v-if="order.remark">📝 备注：{{ order.remark }}</p><p>🧾 下单用户：{{ order.username }}</p><p v-if="order.acceptedAt">接单时间：{{ formatTime(order.acceptedAt) }}</p><p v-if="order.deliveringAt">开始配送：{{ formatTime(order.deliveringAt) }}</p><p v-if="order.completedAt">完成时间：{{ formatTime(order.completedAt) }}</p><p v-if="order.cancelledAt">取消时间：{{ formatTime(order.cancelledAt) }}</p></section>
    <section class="order-section"><h2>商品明细与价格快照</h2><table class="order-table"><thead><tr><th>商品（下单时名称）</th><th>成交单价</th><th>数量</th><th>小计</th></tr></thead><tbody><tr v-for="item in order.items" :key="item.id"><td><span class="order-table-thumb" :style="{ background: item.color || '#ffe3d3' }">{{ item.emoji || '🍽️' }}</span> {{ item.dishName }}</td><td>¥{{ Number(item.unitPrice).toFixed(2) }}</td><td>×{{ item.quantity }}</td><td>¥{{ Number(item.subtotal).toFixed(2) }}</td></tr></tbody><tfoot><tr><td colspan="3" class="order-total-label">合计（后端计算）</td><td class="order-total-value">¥{{ order.totalPrice }}</td></tr></tfoot></table></section>
    <div class="order-detail-actions"><button class="admin-btn-ghost" @click="router.push('/orders')">返回订单列表</button><button class="admin-btn-primary" @click="router.push('/')">继续点餐</button></div>
    <p class="mock-note">订单和金额保存在 Django 数据库；菜品名称、单价、小计为下单时快照，之后修改菜品不会改变此订单。本演示不接入在线支付。</p>
  </div>
</main></div></template>
