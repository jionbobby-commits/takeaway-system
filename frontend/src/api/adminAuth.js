import http from './request'
import { authenticateAccount, cacheCurrentUser, clearSessionCache, getAdminToken, getAdminUser, logoutUser } from './userAuth'

// 与前台共用同一个 Django Session、CSRF 机制和 axios 实例；不保存密码或 Bearer Token。
export const adminHttp = http

export async function loginAdmin(username, password) {
  const user = await authenticateAccount(username, password)
  if (!user?.is_admin) {
    // 普通账号凭据本来可以登录个人端，但不能进入后台；立即注销新会话，避免留下半登录状态。
    try { await http.post('/api/v1/auth/logout/', {}) } finally { clearSessionCache() }
    throw new Error('该账号没有管理员权限（需要活跃的 staff 或 superuser 账号）')
  }
  cacheCurrentUser(user)
  return user
}
export async function logoutAdmin() { await logoutUser() }
export function clearAdminSession() { clearSessionCache() }
export { getAdminUser, getAdminToken }
