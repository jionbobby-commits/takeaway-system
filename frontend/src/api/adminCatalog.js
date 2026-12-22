import { adminHttp } from './adminAuth'
import { normalizeDish, normalizeCategory } from './dish'
import { normalizeOrder } from './order'

function pageParams(params = {}) {
  const query = { page: params.page || 1, page_size: params.pageSize || 100 }
  if (params.keyword) query.keyword = String(params.keyword).trim()
  if (params.categoryId) query.category_id = params.categoryId
  if (params.tagId) query.tag_id = params.tagId
  if (params.isAvailable === true) query.is_available = 'true'
  if (params.isAvailable === false) query.is_available = 'false'
  if (params.sort) query.sort = params.sort
  return query
}

/* 菜品：列表 GET 复用公开筛选，写操作只发送后端真实存在的字段。 */
export async function listDishes(params = {}) {
  const data = await adminHttp.get('/api/v1/admin/dishes/', { params: pageParams(params) })
  return { list: data.items.map(normalizeDish), total: data.total, page: data.page, pageSize: data.page_size }
}
function dishPayload(input, partial = false) {
  const body = {}
  if (input.name !== undefined) body.name = input.name
  if (input.price !== undefined) body.price = String(input.price).trim()
  if (input.categoryId !== undefined || input.category_id !== undefined) {
    const raw = input.categoryId !== undefined ? input.categoryId : input.category_id
    body.category_id = raw === '' || raw === null ? null : Number(raw)
  }
  if (input.description !== undefined) body.description = input.description
  if (input.image !== undefined) body.image = input.image
  if (input.isAvailable !== undefined || input.is_available !== undefined) {
    body.is_available = input.isAvailable !== undefined ? !!input.isAvailable : !!input.is_available
  }
  if (input.tagIds !== undefined || input.tag_ids !== undefined || input.tags !== undefined) {
    const raw = input.tagIds !== undefined ? input.tagIds : (input.tag_ids !== undefined ? input.tag_ids : input.tags)
    body.tag_ids = (raw || []).map((value) => Number(value))
  }
  return partial ? body : body
}
export async function createDish(data) { return normalizeDish(await adminHttp.post('/api/v1/admin/dishes/', dishPayload(data))) }
export async function updateDish(id, data) {
  const body = dishPayload(data, true)
  if (Object.keys(body).length === 0) throw new Error('没有可更新的菜品字段')
  return normalizeDish(await adminHttp.patch('/api/v1/admin/dishes/' + encodeURIComponent(id) + '/', body))
}
export async function deleteDish(id) { return adminHttp.delete('/api/v1/admin/dishes/' + encodeURIComponent(id) + '/') }
export async function setDishStatus(id, isAvailable) { return updateDish(id, { isAvailable }) }

/* 分类：真实字段只有 name 与 sort_order。 */
export async function listCategories(params = {}) {
  const data = await adminHttp.get('/api/v1/admin/categories/', { params: { page: params.page || 1, page_size: params.pageSize || 100 } })
  return data.items.map(normalizeCategory)
}
export async function createCategory(data) {
  const body = { name: data.name }
  if (data.sort_order !== undefined || data.sort !== undefined) body.sort_order = Number(data.sort_order ?? data.sort)
  return normalizeCategory(await adminHttp.post('/api/v1/admin/categories/', body))
}
export async function updateCategory(id, data) {
  const body = {}
  if (data.name !== undefined) body.name = data.name
  if (data.sort_order !== undefined || data.sort !== undefined) body.sort_order = Number(data.sort_order ?? data.sort)
  if (Object.keys(body).length === 0) throw new Error('没有可更新的分类字段')
  return normalizeCategory(await adminHttp.patch('/api/v1/admin/categories/' + encodeURIComponent(id) + '/', body))
}
export async function deleteCategory(id) { return adminHttp.delete('/api/v1/admin/categories/' + encodeURIComponent(id) + '/') }

/* 标签：真实字段只有 name；删除标签会解除关联但不会删除菜品。 */
export async function listTags(params = {}) {
  const data = await adminHttp.get('/api/v1/admin/tags/', { params: { page: params.page || 1, page_size: params.pageSize || 100 } })
  return data.items
}
export async function createTag(data) { return adminHttp.post('/api/v1/admin/tags/', { name: data.name }) }
export async function updateTag(id, data) { return adminHttp.patch('/api/v1/admin/tags/' + encodeURIComponent(id) + '/', { name: data.name }) }
export async function deleteTag(id) { return adminHttp.delete('/api/v1/admin/tags/' + encodeURIComponent(id) + '/') }

/* 管理员订单、用户、统计：全部走 Session + 服务端管理员权限。 */
export async function listAdminOrders(params = {}) {
  const query = { page: params.page || 1, page_size: params.pageSize || 100 }
  if (params.status) query.status = params.status
  if (params.keyword) query.keyword = params.keyword
  const data = await adminHttp.get('/api/v1/admin/orders/', { params: query })
  return { list: data.items.map(normalizeOrder), total: data.total, page: data.page, pageSize: data.page_size }
}
export async function adminOrderAction(id, action) {
  if (!['accept', 'deliver', 'complete', 'cancel'].includes(action)) throw new Error('不支持的订单操作')
  return normalizeOrder(await adminHttp.post('/api/v1/admin/orders/' + encodeURIComponent(id) + '/' + action + '/', {}))
}
export async function getDashboardStats() { return adminHttp.get('/api/v1/admin/stats/') }
export async function listAdminUsers(params = {}) {
  const query = { page: params.page || 1, page_size: params.pageSize || 100 }
  if (params.keyword) query.keyword = params.keyword
  const data = await adminHttp.get('/api/v1/admin/users/', { params: query })
  return { list: data.items, total: data.total, page: data.page, pageSize: data.page_size }
}
export async function setUserActive(id, isActive) {
  return adminHttp.patch('/api/v1/admin/users/' + encodeURIComponent(id) + '/', { is_active: !!isActive })
}
