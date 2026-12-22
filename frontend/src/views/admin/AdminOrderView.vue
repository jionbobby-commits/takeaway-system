<script setup>
import { ref, watch, onMounted } from 'vue'
import { listAdminOrders, adminOrderAction } from '@/api/adminCatalog'
import { ORDER_STATUS_OPTIONS, statusInfo } from '@/api/order'
import { errorText } from '@/api/request'
const keyword = ref(''); const appliedKeyword = ref(''); const statusFilter = ref(''); const orders = ref([]); const total = ref(0); const page = ref(1); const pageSize = 10
const loading = ref(false); const expandedId = ref(null); const msg = ref({ type: '', text: '' }); const busy = ref(''); const counts = ref({ all: 0, pending: 0, delivering: 0, completed: 0 })
function formatTime(value) { if (!value) return '—'; const date = new Date(value); return Number.isNaN(date.getTime()) ? value : date.toLocaleString('zh-CN', { hour12: false }) }
async function loadCounts() { try { const [a,p,d,c] = await Promise.all([listAdminOrders({pageSize:1}), listAdminOrders({pageSize:1,status:'pending'}), listAdminOrders({pageSize:1,status:'delivering'}), listAdminOrders({pageSize:1,status:'completed'})]); counts.value = { all:a.total, pending:p.total, delivering:d.total, completed:c.total } } catch (_) { /* 列表错误已单独展示 */ } }
async function load() {
  loading.value = true; msg.value = { type: '', text: '' }
  try { const data = await listAdminOrders({ page: page.value, pageSize, status: statusFilter.value || undefined, keyword: appliedKeyword.value || undefined }); orders.value = data.list; total.value = data.total }
  catch (error) { msg.value = { type: 'error', text: '订单加载失败：' + errorText(error) } }
  finally { loading.value = false }
}
function search() { appliedKeyword.value = keyword.value.trim(); page.value = 1; load(); loadCounts() }
function reset() { keyword.value = ''; appliedKeyword.value = ''; statusFilter.value = ''; page.value = 1; load(); loadCounts() }
function changePage(next) { if (next < 1 || (next - 1) * pageSize >= total.value) return; page.value = next; load() }
function toggleExpand(id) { expandedId.value = expandedId.value === id ? null : id }
const actionLabels = { accept: '接单', deliver: '开始配送', complete: '完成订单', cancel: '取消订单' }
function actionsFor(status) { if (status === 'pending') return ['accept', 'cancel']; if (status === 'accepted') return ['deliver']; if (status === 'delivering') return ['complete']; return [] }
async function act(order, action) {
  if (!window.confirm('确定对订单 ' + order.orderNo + ' 执行「' + actionLabels[action] + '」吗？')) return
  busy.value = order.id + ':' + action; msg.value = { type: '', text: '' }
  try {
    await adminOrderAction(order.id, action)
    await load(); await loadCounts()
    // load() clears prior notices; set the success feedback after refreshing rows and counters.
    msg.value = { type: 'success', text: '订单 ' + order.orderNo + ' 已执行：' + actionLabels[action] }
  }
  catch (error) { msg.value = { type: 'error', text: errorText(error) } }
  finally { busy.value = '' }
}
watch(statusFilter, () => { page.value = 1; load(); loadCounts() }); onMounted(() => { load(); loadCounts() })
</script>
<template><div class="crud-page">
  <div class="admin-order-stats"><div v-for="item in [{label:'全部订单',value:counts.all,cls:'stat-icon-orange'},{label:'待接单',value:counts.pending,cls:'stat-icon-blue'},{label:'配送中',value:counts.delivering,cls:'stat-icon-green'},{label:'已完成',value:counts.completed,cls:'stat-icon-purple'}]" :key="item.label" class="stat-card"><div :class="['stat-icon', item.cls]">📦</div><div class="stat-body"><div class="stat-value">{{ item.value }}</div><div class="stat-label">{{ item.label }}</div></div></div></div>
  <form class="crud-toolbar" @submit.prevent="search"><div class="crud-filters"><input v-model="keyword" class="crud-search" type="text" placeholder="订单号 / 用户名 / 收货人 / 电话" /><select v-model="statusFilter" class="crud-select"><option value="">全部状态</option><option v-for="opt in ORDER_STATUS_OPTIONS" :key="opt.value" :value="opt.value">{{ opt.label }}</option></select><button type="submit" class="admin-btn-primary btn-sm">查询</button><button type="button" class="admin-btn-ghost btn-sm" @click="reset">重置</button></div></form>
  <div v-if="msg.text" :class="['crud-msg', msg.type]" role="alert">{{ msg.text }}</div>
  <div class="crud-table-wrap"><table class="crud-table"><thead><tr><th>订单号</th><th>用户</th><th>商品</th><th>金额</th><th>状态</th><th>下单时间</th><th>操作</th></tr></thead><tbody>
    <tr v-if="loading"><td colspan="7" class="crud-empty">订单加载中…</td></tr><tr v-else-if="orders.length === 0"><td colspan="7" class="crud-empty">暂无符合条件的订单</td></tr>
    <template v-for="order in orders" :key="order.id"><tr><td class="order-no-cell">{{ order.orderNo }}</td><td>{{ order.username }}</td><td>{{ order.items.reduce((sum, item) => sum + item.quantity, 0) }} 件</td><td class="crud-price">¥{{ order.totalPrice }}</td><td><span :class="['order-status', statusInfo(order.status).className]">{{ statusInfo(order.status).label }}</span></td><td>{{ formatTime(order.createdAt) }}</td><td><button class="btn-sm btn-edit" @click="toggleExpand(order.id)">{{ expandedId === order.id ? '收起' : '明细' }}</button></td></tr>
    <tr v-if="expandedId === order.id" class="order-detail-row"><td colspan="7"><div class="order-expand"><div v-for="item in order.items" :key="item.id" class="order-expand-item"><span>{{ item.name }} ×{{ item.quantity }}（单价快照 ¥{{ item.unitPrice }}）</span><span>小计 ¥{{ item.subtotal }}</span></div><div class="order-expand-address">👤 {{ order.recipient }} · 📞 {{ order.phone }} · 📍 {{ order.address }}<span v-if="order.remark"> · 备注：{{ order.remark }}</span></div><div class="order-expand-address">状态说明：{{ statusInfo(order.status).hint }}</div><div v-if="actionsFor(order.status).length" style="display:flex; gap:8px; margin-top:10px"><button v-for="action in actionsFor(order.status)" :key="action" :class="action === 'cancel' ? 'admin-btn-ghost btn-sm' : 'admin-btn-primary btn-sm'" :disabled="busy === order.id + ':' + action" @click="act(order, action)">{{ busy === order.id + ':' + action ? '处理中…' : actionLabels[action] }}</button></div></div></td></tr></template>
  </tbody></table></div>
  <div v-if="total > pageSize" class="sort-bar" style="justify-content:center; margin-top:16px"><button :disabled="page <= 1" @click="changePage(page - 1)">上一页</button><span class="state-tip" style="padding:8px">第 {{ page }} / {{ Math.ceil(total / pageSize) }} 页，共 {{ total }} 条</span><button :disabled="page * pageSize >= total" @click="changePage(page + 1)">下一页</button></div>
  <p class="crud-mock-note">订单动作由后端状态机校验：待接单可接单/取消；已接单可开始配送；配送中可完成。页面不提供任意状态下拉，防止非法跳转。</p>
</div></template>
