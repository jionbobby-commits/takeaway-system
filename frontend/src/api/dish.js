import http from './request'
import { STATIC_DEMO } from '@/config/runtime'
import staticDemoCatalog from '@/data/staticDemoCatalog.json'

// emoji 与渐变色仅用于没有图片时的界面装饰，由真实名称/ID 派生，不是后端数据或销量等业务指标。
const COLORS = ['#fff0e6', '#fff6dd', '#ffe9e2', '#eef7e8', '#e8f4ff', '#f3edff']
export function decorativeEmoji(dish = {}) {
  const text = String(dish.name || '') + ' ' + String(dish.category_name || dish.categoryName || '')
  if (/奶茶|茶饮|饮|咖啡|橙汁|果汁/.test(text)) return '🥤'
  if (/鸡|汉堡|堡/.test(text)) return '🍗'
  if (/面/.test(text)) return '🍜'
  if (/饭|盖饭/.test(text)) return '🍛'
  if (/寿司/.test(text)) return '🍣'
  if (/披萨|意面/.test(text)) return '🍕'
  if (/甜|蛋糕|小吃/.test(text)) return '🍰'
  if (/素|轻食|沙拉/.test(text)) return '🥗'
  return '🍲'
}
export function decorativeColor(id) { return COLORS[(Number(id) || 0) % COLORS.length] }

export function normalizeDish(dish) {
  const tagObjects = Array.isArray(dish.tags) ? dish.tags : []
  return {
    ...dish,
    price: dish.price,
    priceNumber: Number(dish.price),
    categoryId: dish.category_id ?? null,
    categoryName: dish.category_name || '未分类',
    isAvailable: dish.is_available !== false,
    is_available: dish.is_available !== false,
    tagIds: tagObjects.map((tag) => tag.id),
    tags: tagObjects.map((tag) => tag.name),
    tagObjects,
    emoji: decorativeEmoji(dish),
    color: decorativeColor(dish.id)
  }
}
export function normalizeCategory(category) {
  const id = Number(category.id) || 0
  return {
    ...category,
    id,
    sort_order: category.sort_order ?? 0,
    sort: category.sort_order ?? 0,
    emoji: ['🍱', '🍔', '🍜', '🥤', '🍣', '🍰', '🥗', '🍕'][Math.abs(id) % 8]
  }
}

export async function getDishList(params = {}) {
  const query = {
    page: params.page || 1,
    page_size: params.pageSize || params.page_size || 12
  }
  if (params.categoryId || params.category_id) query.category_id = params.categoryId || params.category_id
  if (params.keyword) query.keyword = params.keyword
  if (params.tagId || params.tag_id) query.tag_id = params.tagId || params.tag_id
  if (params.isAvailable === true || params.is_available === true) query.is_available = 'true'
  if (params.isAvailable === false || params.is_available === false) query.is_available = 'false'
  if (params.sort) query.sort = params.sort
  if (STATIC_DEMO) return staticDemoDishList(params)
  const data = await http.get('/api/v1/dishes/', { params: query })
  return { list: data.items.map(normalizeDish), total: data.total, page: data.page, pageSize: data.page_size }
}

// GitHub Pages 只能托管静态文件。此函数只筛选随构建发布的本地种子快照，
// 并在页面顶部明确标记“静态展示”；它不是实时 API 数据，也不写回数据库。
function staticDemoDishList(params = {}) {
  const page = Math.max(1, Number(params.page) || 1)
  const pageSize = Math.max(1, Number(params.pageSize || params.page_size) || 12)
  const categoryId = params.categoryId ?? params.category_id
  const tagId = params.tagId ?? params.tag_id
  const keyword = String(params.keyword || '').trim().toLowerCase()
  let rows = staticDemoCatalog.dishes.slice()
  if (params.isAvailable === true || params.is_available === true) rows = rows.filter((dish) => dish.is_available === true)
  if (params.isAvailable === false || params.is_available === false) rows = rows.filter((dish) => dish.is_available === false)
  if (categoryId) rows = rows.filter((dish) => Number(dish.category_id) === Number(categoryId))
  if (tagId) rows = rows.filter((dish) => dish.tags.some((tag) => tag.id === Number(tagId)))
  if (keyword) rows = rows.filter((dish) => dish.name.toLowerCase().includes(keyword))
  if (params.sort === 'price_asc') rows.sort((a, b) => Number(a.price) - Number(b.price) || a.id - b.id)
  if (params.sort === 'price_desc') rows.sort((a, b) => Number(b.price) - Number(a.price) || a.id - b.id)
  const total = rows.length
  const start = (page - 1) * pageSize
  return { list: rows.slice(start, start + pageSize).map(normalizeDish), total, page, pageSize }
}

export async function getDishDetail(id) {
  if (STATIC_DEMO) {
    const raw = staticDemoCatalog.dishes.find((dish) => String(dish.id) === String(id))
    if (!raw) { const error = new Error('菜品不存在'); error.status = 404; throw error }
    return normalizeDish(raw)
  }
  return normalizeDish(await http.get('/api/v1/dishes/' + encodeURIComponent(id) + '/'))
}
export async function getCategories() {
  if (STATIC_DEMO) return staticDemoCatalog.categories.map(normalizeCategory)
  const data = await http.get('/api/v1/categories/', { params: { page: 1, page_size: 100 } })
  return data.items.map(normalizeCategory)
}
export async function getTags(params = {}) {
  if (STATIC_DEMO) return { list: staticDemoCatalog.tags.slice(), total: staticDemoCatalog.tags.length, page: 1, pageSize: params.pageSize || params.page_size || 100 }
  const data = await http.get('/api/v1/tags/', { params: { page: params.page || 1, page_size: params.pageSize || 100 } })
  return { list: data.items, total: data.total, page: data.page, pageSize: data.page_size }
}
