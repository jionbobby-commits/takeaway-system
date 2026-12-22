<script setup>
import { reactive, ref, onBeforeUnmount } from 'vue'
import { useRouter } from 'vue-router'
import { registerUser } from '@/api/userAuth'
import { errorText } from '@/api/request'
import { STATIC_DEMO, STATIC_DEMO_MESSAGE } from '@/config/runtime'
const logoUrl = import.meta.env.BASE_URL + 'images/logo.svg'
const router = useRouter()
const form = reactive({ username: '', password: '', confirm: '' }); const errors = reactive({}); const loading = ref(false); const errorMsg = ref(''); const successMsg = ref(''); let timer = null
function validate() {
  Object.keys(errors).forEach((key) => delete errors[key]); const username = form.username.trim()
  if (!username) errors.username = '请输入用户名'; else if (username.length > 150) errors.username = '用户名最多 150 个字符'
  if (!form.password) errors.password = '请输入密码'; else if (form.password.length < 8) errors.password = '密码至少 8 位，不能是纯数字或过于常见的密码'
  if (!form.confirm) errors.confirm = '请再次输入密码'; else if (form.confirm !== form.password) errors.confirm = '两次输入的密码不一致'
  return Object.keys(errors).length === 0
}
async function onSubmit() {
  errorMsg.value = ''; successMsg.value = ''; if (STATIC_DEMO) { errorMsg.value = STATIC_DEMO_MESSAGE; return } if (!validate()) return; loading.value = true
  try { await registerUser({ username: form.username.trim(), password: form.password }); successMsg.value = '注册成功，账号已保存到 Django。正在前往登录页…'; timer = setTimeout(() => router.push({ path: '/login', query: { registered: '1', username: form.username.trim() } }), 800) }
  catch (error) { errorMsg.value = errorText(error) }
  finally { loading.value = false }
}
onBeforeUnmount(() => clearTimeout(timer))
</script>
<template><div class="auth-page"><div class="auth-card auth-card-wide"><div class="auth-head"><img class="auth-logo" :src="logoUrl" alt="外卖点餐系统" /><h1>注册新账号</h1><p>普通用户注册</p></div>
  <div v-if="STATIC_DEMO" class="static-demo-notice" role="note">ℹ️ {{ STATIC_DEMO_MESSAGE }}</div>
  <form class="auth-form" @submit.prevent="onSubmit" novalidate><label class="login-field"><span class="login-label">用户名 <i class="req">*</i></span><input v-model="form.username" type="text" autocomplete="username" maxlength="150" placeholder="字母、数字或 @ . + - _" :disabled="loading || STATIC_DEMO" /><span v-if="errors.username" class="field-error">{{ errors.username }}</span></label><label class="login-field"><span class="login-label">密码 <i class="req">*</i></span><input v-model="form.password" type="password" autocomplete="new-password" placeholder="至少 8 位，避免常见或纯数字密码" :disabled="loading || STATIC_DEMO" /><span v-if="errors.password" class="field-error">{{ errors.password }}</span></label><label class="login-field"><span class="login-label">确认密码 <i class="req">*</i></span><input v-model="form.confirm" type="password" autocomplete="new-password" placeholder="请再次输入密码" :disabled="loading || STATIC_DEMO" /><span v-if="errors.confirm" class="field-error">{{ errors.confirm }}</span></label>
  <div v-if="errorMsg" class="login-error" role="alert">⚠️ {{ errorMsg }}</div><div v-if="successMsg" class="login-success" role="status">✅ {{ successMsg }}</div><button type="submit" class="login-submit" :disabled="loading || STATIC_DEMO">{{ STATIC_DEMO ? '静态展示 · 注册不可用' : (loading ? '注册中…' : '注 册') }}</button></form>
  <div class="auth-switch">已有账号？<router-link to="/login">返回登录</router-link></div><div v-if="STATIC_DEMO" class="login-mock-hint">静态展示不会注册账号，也不会上传任何输入；请前往本地完整版创建账号。</div><div v-else class="login-mock-hint">注册只提交用户名和密码，由 Django 校验并哈希保存密码；注册成功不会自动登录。管理员账号由负责人通过 Django 命令行创建，不开放前台注册。</div><router-link to="/" class="login-back-front">← 返回首页</router-link></div></div></template>
