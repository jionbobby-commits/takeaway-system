import { reactive } from 'vue'
import http, { ensureCsrf } from './request'

// Django Session 是唯一登录依据；localStorage 仅缓存界面所需的安全字段，不保存 token 或密码。
const USER_KEY = 'waimai_user'
const ADMIN_KEY = 'waimai_admin_user'
function read(key) {
  try { const value = JSON.parse(localStorage.getItem(key) || 'null'); return value && typeof value === 'object' ? value : null } catch { return null }
}
const authState = reactive({ user: read(USER_KEY), admin: read(ADMIN_KEY) })
function write(key, value) {
  if (value) localStorage.setItem(key, JSON.stringify(value))
  else localStorage.removeItem(key)
}

export function cacheCurrentUser(user) {
  authState.user = user || null
  write(USER_KEY, user)
  if (user?.is_admin) { authState.admin = user; write(ADMIN_KEY, user) }
  else { authState.admin = null; localStorage.removeItem(ADMIN_KEY) }
}
export function clearSessionCache() {
  authState.user = null
  authState.admin = null
  localStorage.removeItem(USER_KEY)
  localStorage.removeItem('waimai_token')
  localStorage.removeItem('waimai_admin_token')
  localStorage.removeItem('waimai_users')
  localStorage.removeItem(ADMIN_KEY)
}
if (typeof window !== 'undefined') {
  window.addEventListener('takeaway-auth-expired', () => {
    authState.user = read(USER_KEY)
    authState.admin = read(ADMIN_KEY)
  })
}
export function getUser() { return authState.user }
export function getAdminUser() { return authState.admin }
export function getUserToken() { return authState.user ? 'session' : '' }
export function getAdminToken() { return authState.admin ? 'session' : '' }

export async function authenticateAccount(username, password) {
  await ensureCsrf()
  return http.post('/api/v1/auth/login/', { username: String(username || '').trim(), password })
}
export async function loginUser(username, password) {
  const user = await authenticateAccount(username, password)
  cacheCurrentUser(user)
  return user
}
export async function registerUser({ username, password }) {
  await ensureCsrf()
  return http.post('/api/v1/auth/register/', { username: String(username || '').trim(), password })
}
export async function logoutUser() {
  try { await http.post('/api/v1/auth/logout/', {}) }
  finally { clearSessionCache() }
}
export async function getCurrentUser() {
  const user = await http.get('/api/v1/auth/me/')
  cacheCurrentUser(user)
  return user
}
