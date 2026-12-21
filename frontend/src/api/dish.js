/**
 * 菜品 / 分类接口封装。
 *
 * 当前 VITE_USE_MOCK=true 时返回 src/mock/data.js 本地数据；
 * 改为 false 后走 Axios 请求 Django 后端（尚未联调，接口路径为约定占位）。
 *
 * 【TODO / 待与张文博确认】
 * 1. 后端实际端口与接口前缀（当前 baseURL 默认 http://127.0.0.1:8000，路径暂写 /api/...）；
 * 2. 列表响应是否为 { code, message, data: { list, total, page, pageSize } }；
 * 3. 分类、菜品字段名是否与 mock 一致（id / name / price / image / categoryId ...）；
 * 4. 图片字段：mock 用 emoji + 渐变色块占位，后端接入后返回真实图片 URL。
 */
import http from './request'
import { mockDishes, mockCategories } from '@/mock/data'

const USE_MOCK = import.meta.env.VITE_USE_MOCK === 'true'

/** Mock 模式下的本地过滤 / 排序 / 分页（仅用于首页演示，不代表后端逻辑） */
function filterMockDishes(params = {}) {
  let list = [...mockDishes]
  if (params.categoryId) {
    list = list.filter((d) => d.categoryId === Number(params.categoryId))
  }
  if (params.keyword) {
    const kw = String(params.keyword).trim()
    list = list.filter(
      (d) => d.name.includes(kw) || (d.description || '').includes(kw)
    )
  }
  if (params.tag) {
    list = list.filter((d) => (d.tags || []).includes(params.tag))
  }
  if (params.sort === 'sales') {
    list.sort((a, b) => b.sales - a.sales)
  } else if (params.sort === 'price_asc') {
    list.sort((a, b) => a.price - b.price)
  } else if (params.sort === 'price_desc') {
    list.sort((a, b) => b.price - a.price)
  }
  const page = Number(params.page) || 1
  const pageSize = Number(params.pageSize) || list.length
  const start = (page - 1) * pageSize
  return {
    list: list.slice(start, start + pageSize),
    total: list.length,
    page,
    pageSize
  }
}

/**
 * 菜品列表
 * @param {Object} params categoryId / keyword / tag / sort / page / pageSize
 * TODO(对接 Django): GET /api/dishes/
 */
export function getDishList(params = {}) {
  if (USE_MOCK) return Promise.resolve(filterMockDishes(params))
  return http.get('/api/dishes/', { params })
}

/**
 * 菜品详情
 * TODO(对接 Django): GET /api/dishes/{id}/
 */
export function getDishDetail(id) {
  if (USE_MOCK) {
    const dish = mockDishes.find((d) => String(d.id) === String(id))
    return dish
      ? Promise.resolve(dish)
      : Promise.reject(new Error('菜品不存在'))
  }
  return http.get(`/api/dishes/${id}/`)
}

/**
 * 菜品分类列表
 * TODO(对接 Django): GET /api/categories/
 */
export function getCategories() {
  if (USE_MOCK) return Promise.resolve(mockCategories)
  return http.get('/api/categories/')
}
