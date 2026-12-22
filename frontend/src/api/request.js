import axios from 'axios'
import { STATIC_DEMO, staticDemoError } from '@/config/runtime'

// 所有业务请求走 Vite 同源代理 /api -> Django，不跨域；登录态由 HttpOnly Session Cookie 携带。
const SAFE_METHODS = new Set(['get', 'head', 'options', 'trace'])
const service = axios.create({ baseURL: '', withCredentials: true, timeout: 15000 })

function cookieValue(name) {
  const prefix = name + '='
  for (const part of document.cookie.split(';')) {
    const item = part.trim()
    if (item.startsWith(prefix)) return decodeURIComponent(item.slice(prefix.length))
  }
  return ''
}

let csrfRequest = null
// 先取得 CSRF Cookie，再把它放进 X-CSRFToken；匿名访问受保护接口仍由后端返回 401。
export async function ensureCsrf() {
  if (STATIC_DEMO) throw staticDemoError()
  const existing = cookieValue('csrftoken')
  if (existing) return existing
  if (!csrfRequest) {
    csrfRequest = axios.get('/api/v1/auth/csrf/', { withCredentials: true })
      .then((response) => {
        const token = cookieValue('csrftoken')
        if (!token) throw new Error('未能取得 CSRF 凭证，请检查 Django 服务和代理配置')
        return token
      })
      .finally(() => { csrfRequest = null })
  }
  return csrfRequest
}

export function errorText(error) {
  const details = error?.errors && typeof error.errors === 'object'
    ? Object.entries(error.errors).map(([field, messages]) => field + ': ' + (Array.isArray(messages) ? messages.join('；') : String(messages))).join('；')
    : ''
  const primary = error?.message || '请求失败'
  if (!details) return primary
  return details.includes(primary) ? details : primary + '：' + details
}

function apiError(payload, fallback) {
  const error = new Error(payload?.message || fallback)
  error.code = payload?.code
  error.errors = payload?.errors || {}
  error.status = payload?.status
  return error
}

service.interceptors.request.use(async (config) => {
  // 静态模式只允许读取本地打包快照（dish.js）；认证、订单和管理绝不发送伪请求。
  if (STATIC_DEMO) return Promise.reject(staticDemoError())
  config.headers = config.headers || {}
  config.headers.Accept = 'application/json'
  const method = String(config.method || 'get').toLowerCase()
  if (!SAFE_METHODS.has(method)) config.headers['X-CSRFToken'] = await ensureCsrf()
  return config
})

service.interceptors.response.use(
  (response) => {
    const payload = response.data
    if (payload && typeof payload === 'object' && payload.code === 0) return payload.data
    return Promise.reject(apiError(payload, '后端响应格式不正确'))
  },
  (error) => {
    if (error?.code === 'STATIC_DEMO') return Promise.reject(error)
    const response = error.response
    const payload = response?.data
    if (response?.status === 401) {
      localStorage.removeItem('waimai_user')
      localStorage.removeItem('waimai_admin_user')
      window.dispatchEvent(new Event('takeaway-auth-expired'))
    }
    let message = payload?.message
    if (!message && error.code === 'ECONNABORTED') message = '请求超时，请确认 Django 后端已启动'
    if (!message && !response) message = '无法连接后端服务，请确认 Django 已在 127.0.0.1:8000 运行'
    const wrapped = apiError(
      payload && typeof payload === 'object' ? payload : {},
      message || (response ? '请求失败（HTTP ' + response.status + '）' : error.message || '请求失败')
    )
    if (response?.status && !wrapped.status) wrapped.status = response.status
    if (response ? !payload?.message : false) wrapped.message = message
    return Promise.reject(wrapped)
  }
)

export default service
