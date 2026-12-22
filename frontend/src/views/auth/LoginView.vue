<script setup>
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { loginUser } from '@/api/userAuth'
import { errorText } from '@/api/request'
import { STATIC_DEMO, STATIC_DEMO_MESSAGE } from '@/config/runtime'
const logoUrl = import.meta.env.BASE_URL + 'images/logo.svg'
const route = useRoute(); const router = useRouter()
const username = ref(typeof route.query.username === 'string' ? route.query.username : ''); const password = ref(''); const loading = ref(false); const errorMsg = ref(''); const fieldError = ref('')
function validate() { if (!username.value.trim()) { fieldError.value = '请输入用户名'; return false } if (!password.value) { fieldError.value = '请输入密码'; return false } fieldError.value = ''; return true }
async function onSubmit() {
  errorMsg.value = ''; if (STATIC_DEMO) { errorMsg.value = STATIC_DEMO_MESSAGE; return } if (!validate()) return; loading.value = true
  try {
    const user = await loginUser(username.value.trim(), password.value)
    const requested = typeof route.query.redirect === 'string' && route.query.redirect.startsWith('/') && !route.query.redirect.startsWith('//') ? route.query.redirect : null
    if (requested && !(user.is_admin && requested.startsWith('/admin'))) router.push(requested)
    else router.push(user.is_admin ? '/admin' : '/user')
  } catch (error) { errorMsg.value = errorText(error) }
  finally { loading.value = false }
}
</script>
<template><div class="auth-page"><div class="auth-card"><div class="auth-head"><img class="auth-logo" :src="logoUrl" alt="外卖点餐系统" /><h1>外卖点餐系统</h1><p>用户登录</p></div>
  <div v-if="STATIC_DEMO" class="static-demo-notice" role="note">ℹ️ {{ STATIC_DEMO_MESSAGE }}</div>
  <div v-if="route.query.registered === '1'" class="login-success" role="status">✅ 注册成功，请使用新账号登录</div>
  <form class="auth-form" @submit.prevent="onSubmit"><label class="login-field"><span class="login-label">用户名</span><input v-model="username" type="text" autocomplete="username" placeholder="请输入用户名" :disabled="loading || STATIC_DEMO" /></label><label class="login-field"><span class="login-label">密码</span><input v-model="password" type="password" autocomplete="current-password" placeholder="请输入密码" :disabled="loading || STATIC_DEMO" /></label><div v-if="fieldError" class="login-error" role="alert">⚠️ {{ fieldError }}</div><div v-if="errorMsg" class="login-error" role="alert">⚠️ {{ errorMsg }}</div><button type="submit" class="login-submit" :disabled="loading || STATIC_DEMO">{{ STATIC_DEMO ? '静态展示 · 登录不可用' : (loading ? '登录中…' : '登 录') }}</button></form>
  <div class="auth-switch">还没有账号？<router-link to="/register">立即注册</router-link></div>
  <div v-if="STATIC_DEMO" class="login-mock-hint">静态展示不会发送登录请求，也不会写入登录状态；账号、密码与 Session 仅在本地完整版中有效。</div><div v-else class="login-mock-hint">登录由 Django Session Cookie 保持，密码在服务端使用哈希校验，浏览器不保存密码或 Token。管理员请使用 <router-link to="/admin/login">管理员入口</router-link>。</div><router-link to="/" class="login-back-front">← 返回首页</router-link></div></div></template>
