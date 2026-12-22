// 运行模式仅由 Vite 构建时环境变量决定；本地开发默认走真实 /api，不受静态展示代码影响。
export const STATIC_DEMO = import.meta.env.VITE_STATIC_DEMO === 'true'

export const STATIC_DEMO_MESSAGE = '当前为 GitHub Pages 静态展示：未连接线上 Django，登录、注册、下单和管理后台不可用。完整功能请在本地启动后端与前端体验。'

export function staticDemoError() {
  const error = new Error(STATIC_DEMO_MESSAGE)
  error.code = 'STATIC_DEMO'
  error.status = 503
  return error
}
