<script setup>
import { ref, onMounted } from 'vue'
import { listAdminUsers, setUserActive } from '@/api/adminCatalog'
import { getAdminUser } from '@/api/userAuth'
import { errorText } from '@/api/request'
const users = ref([]); const total = ref(0); const page = ref(1); const pageSize = 10; const keyword = ref(''); const appliedKeyword = ref(''); const loading = ref(false); const msg = ref({ type: '', text: '' }); const busyId = ref(null)
const current = getAdminUser()
function formatTime(value) { if (!value) return '—'; const date = new Date(value); return Number.isNaN(date.getTime()) ? value : date.toLocaleString('zh-CN', { hour12: false }) }
async function load() { loading.value = true; try { const data = await listAdminUsers({ page: page.value, pageSize, keyword: appliedKeyword.value || undefined }); users.value = data.list; total.value = data.total } catch (error) { msg.value = { type: 'error', text: errorText(error) } } finally { loading.value = false } }
function search() { appliedKeyword.value = keyword.value.trim(); page.value = 1; msg.value = { type: '', text: '' }; load() }
function changePage(next) { if (next < 1 || (next - 1) * pageSize >= total.value) return; page.value = next; load() }
function roleName(user) { if (user.is_superuser) return '超级管理员'; if (user.is_admin) return '管理员'; return '普通用户' }
function canToggle(user) { if (user.id === current?.id) return false; if (user.is_superuser && !current?.is_superuser) return false; return true }
async function toggle(user) {
  const next = !user.is_active; if (!window.confirm('确定' + (next ? '启用' : '停用') + '用户「' + user.username + '」吗？')) return
  busyId.value = user.id; msg.value = { type: '', text: '' }
  try { await setUserActive(user.id, next); msg.value = { type: 'success', text: '用户「' + user.username + '」已' + (next ? '启用' : '停用') }; await load() }
  catch (error) { msg.value = { type: 'error', text: errorText(error) } }
  finally { busyId.value = null }
}
onMounted(load)
</script>
<template><div class="crud-page">
  <form class="crud-toolbar" @submit.prevent="search"><div class="crud-filters"><input v-model="keyword" class="crud-search" type="text" placeholder="搜索用户名" /><button type="submit" class="admin-btn-primary btn-sm">查询</button><button type="button" class="admin-btn-ghost btn-sm" @click="keyword = ''; search()">重置</button></div></form>
  <div v-if="msg.text" :class="['crud-msg', msg.type]" role="alert">{{ msg.text }}</div>
  <div class="crud-table-wrap"><table class="crud-table"><thead><tr><th>ID</th><th>用户名</th><th>角色</th><th>注册时间</th><th>账号状态</th><th>操作</th></tr></thead><tbody>
    <tr v-if="loading"><td colspan="6" class="crud-empty">用户加载中…</td></tr><tr v-else-if="users.length === 0"><td colspan="6" class="crud-empty">暂无符合条件的用户</td></tr>
    <tr v-for="user in users" :key="user.id"><td>{{ user.id }}</td><td class="crud-dish-name">{{ user.username }}</td><td>{{ roleName(user) }}</td><td>{{ formatTime(user.date_joined) }}</td><td><span :class="['status-pill', user.is_active ? 'st-on' : 'st-off']">{{ user.is_active ? '正常' : '已停用' }}</span></td><td><button class="btn-sm btn-toggle" :disabled="!canToggle(user) || busyId === user.id" :title="!canToggle(user) ? '不能停用自己，或当前账号无权修改超级管理员' : ''" @click="toggle(user)">{{ busyId === user.id ? '处理中…' : (user.is_active ? '停用' : '启用') }}</button></td></tr>
  </tbody></table></div>
  <div v-if="total > pageSize" class="sort-bar" style="justify-content:center; margin-top:16px"><button :disabled="page <= 1" @click="changePage(page - 1)">上一页</button><span class="state-tip" style="padding:8px">第 {{ page }} / {{ Math.ceil(total / pageSize) }} 页，共 {{ total }} 条</span><button :disabled="page * pageSize >= total" @click="changePage(page + 1)">下一页</button></div>
  <p class="crud-mock-note">用户数据来自 Django auth_user 的安全字段，接口不返回密码哈希。不能停用当前登录账号；非超级管理员不能修改超级管理员账号。停用后该用户无法再登录。</p>
</div></template>
