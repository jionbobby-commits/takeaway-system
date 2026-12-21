/**
 * Axios 实例与统一拦截器（Django 对接预留）。
 *
 * 【待与张文博确认】后端统一响应结构暂按约定：
 *   { code: 0, message: 'success', data: {...} }
 *   code === 0 表示成功；非 0 表示业务错误。
 * 成功时响应拦截器直接返回 data 字段，页面中 `const data = await xxxApi()` 即可拿到业务数据。
 *
 * baseURL 由 .env.development / .env.production 的 VITE_API_BASE_URL 配置，
 * 默认 http://127.0.0.1:8000（端口、接口前缀待确认）。
 */
import axios from 'axios'

const service = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000',
  timeout: 10000
})

// 请求拦截器：自动携带 JWT Token（登录接口对接后写入 localStorage.waimai_token）
service.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('waimai_token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => Promise.reject(error)
)

// 响应拦截器：统一解包与错误处理
service.interceptors.response.use(
  (response) => {
    const res = response.data
    // 非标准结构（如文件流、纯文本）直接返回
    if (res === null || typeof res !== 'object' || !('code' in res)) {
      return res
    }
    if (res.code === 0) {
      return res.data
    }
    // TODO(对接 Django)：后续可接入全局消息提示组件；当前仅打印控制台
    console.error('[API] 业务错误：', res.message || 'Business Error')
    return Promise.reject(new Error(res.message || 'Business Error'))
  },
  (error) => {
    const status = error.response?.status
    if (status === 401) {
      // Token 失效：清除登录态并跳转登录页（登录页为后续迭代）
      localStorage.removeItem('waimai_token')
      localStorage.removeItem('waimai_user')
      if (location.pathname !== '/login') {
        location.href = '/login?redirect=' + encodeURIComponent(location.pathname)
      }
    } else if (status === 403) {
      console.error('[API] 没有权限访问该资源（403）')
    } else if (status === 404) {
      console.error('[API] 请求的资源不存在（404）')
    } else if (status >= 500) {
      console.error('[API] 服务器异常，请稍后重试（', status, '）')
    } else {
      console.error('[API] 请求失败：', error.response?.data?.message || error.message)
    }
    return Promise.reject(error)
  }
)

export default service
