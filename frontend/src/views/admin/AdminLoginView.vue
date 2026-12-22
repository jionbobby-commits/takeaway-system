<script setup>
import { ref, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { loginAdmin } from '@/api/adminAuth'
import { getUser } from '@/api/userAuth'
import { errorText } from '@/api/request'
import { STATIC_DEMO, STATIC_DEMO_MESSAGE } from '@/config/runtime'
const logoUrl = import.meta.env.BASE_URL + 'images/logo.svg'
const route = useRoute(); const router = useRouter()
const username = ref(''); const password = ref(''); const loading = ref(false); const errorMsg = ref(route.query.reason === 'forbidden' ? '当前登录账号不是管理员，请使用管理员账号重新登录。' : '')
const frontUser = computed(() => getUser())
async function onSubmit() {
  errorMsg.value = ''; if (STATIC_DEMO) { errorMsg.value = STATIC_DEMO_MESSAGE; return } if (!username.value.trim() || !password.value) { errorMsg.value = '请输入账号和密码'; return }
  loading.value = true
  try {
    await loginAdmin(username.value.trim(), password.value)
    const redirect = typeof route.query.redirect === 'string' && route.query.redirect.startsWith('/admin') ? route.query.redirect : '/admin'
    router.push(redirect)
  } catch (error) { errorMsg.value = errorText(error) }
  finally { loading.value = false }
}
</script>
<template><div class="admin-login-page"><div class="admin-login-card"><div class="admin-login-head"><img class="admin-login-logo" :src="logoUrl" alt="外卖点餐系统" /><h1>外卖点餐系统</h1><p>后台管理登录（仅管理员）</p></div>
  <div v-if="STATIC_DEMO" class="static-demo-notice" role="note">ℹ️ {{ STATIC_DEMO_MESSAGE }}</div>
  <form class="admin-login-form" @submit.prevent="onSubmit"><label class="login-field"><span class="login-label">管理员账号</span><input v-model="username" type="text" autocomplete="username" placeholder="请输入管理员用户名" :disabled="loading || STATIC_DEMO" /></label><label class="login-field"><span class="login-label">密码</span><input v-model="password" type="password" autocomplete="current-password" placeholder="请输入密码" :disabled="loading || STATIC_DEMO" /></label><div v-if="errorMsg" class="login-error" role="alert">⚠️ {{ errorMsg }}</div><button type="submit" class="login-submit" :disabled="loading || STATIC_DEMO">{{ STATIC_DEMO ? '静态展示 · 后台不可用' : (loading ? '登录中…' : '登 录') }}</button></form>
  <div v-if="STATIC_DEMO" class="login-mock-hint">静态展示不提供后台管理或账号数据；管理端仅在本地真实后端运行时可用。</div><div v-else class="login-mock-hint">管理员需是活跃的 staff 或 superuser 账号，由负责人在本机用 Django 命令创建。这里使用真实 Session + CSRF 登录；前端隐藏菜单不能替代后端权限校验。</div>
  <div v-if="frontUser && !frontUser.is_admin" class="auth-switch">当前登录为普通用户 <strong>{{ frontUser.username }}</strong>，<router-link to="/user">返回个人中心</router-link></div>
  <router-link to="/" class="login-back-front">← 返回前台首页</router-link></div></div></template>
