import http from './request'
import { decorativeEmoji, decorativeColor } from './dish'

export const ORDER_STATUS = {
  pending: { label: '待接单', className: 'st-pending', hint: '等待商家接单，可取消订单' },
  accepted: { label: '已接单', className: 'st-paid', hint: '商家已接单，正在准备中' },
  delivering: { label: '配送中', className: 'st-delivering', hint: '订单配送中，收到餐品后请确认收货' },
  completed: { label: '已完成', className: 'st-completed', hint: '订单已完成' },
  cancelled: { label: '已取消', className: 'st-cancelled', hint: '订单已取消' }
}
export const ORDER_STATUS_OPTIONS = Object.keys(ORDER_STATUS).map((value) => ({ value, label: ORDER_STATUS[value].label }))
export function statusInfo(status) { return ORDER_STATUS[status] || { label: status || '未知', className: 'st-pending', hint: '' } }

export function normalizeOrder(order) {
  return {
    ...order,
    orderNo: order.order_no,
    totalPrice: order.total_amount,
    totalNumber: Number(order.total_amount),
    createdAt: order.created_at,
    updatedAt: order.updated_at,
    acceptedAt: order.accepted_at,
    deliveringAt: order.delivering_at,
    completedAt: order.completed_at,
    cancelledAt: order.cancelled_at,
    items: (order.items || []).map((item) => ({
      ...item,
      name: item.dish_name,
      dishName: item.dish_name,
      price: item.unit_price,
      unitPrice: item.unit_price,
      dishId: item.dish_id,
      emoji: decorativeEmoji({ name: item.dish_name }),
      color: decorativeColor(item.dish_id)
    }))
  }
}
function unpackPage(data) {
  return { list: data.items.map(normalizeOrder), total: data.total, page: data.page, pageSize: data.page_size }
}

export async function createOrder(payload) {
  // 只提交商品 ID、数量、收货信息和备注。金额、订单号、状态、归属用户全部由 Django 决定。
  const body = {
    items: (payload.items || []).map((item) => ({ dish_id: Number(item.dishId ?? item.dish_id), quantity: Number(item.quantity) })),
    recipient: String(payload.recipient || '').trim(),
    phone: String(payload.phone || '').trim(),
    address: String(payload.address || '').trim(),
    remark: String(payload.remark || '').trim()
  }
  return normalizeOrder(await http.post('/api/v1/orders/', body))
}
export async function listOrders(params = {}) {
  const query = { page: params.page || 1, page_size: params.pageSize || 10 }
  if (params.status) query.status = params.status
  return unpackPage(await http.get('/api/v1/orders/', { params: query }))
}
export async function getOrder(id) { return normalizeOrder(await http.get('/api/v1/orders/' + encodeURIComponent(id) + '/')) }
export async function cancelOrder(id) { return normalizeOrder(await http.post('/api/v1/orders/' + encodeURIComponent(id) + '/cancel/', {})) }
export async function confirmOrder(id) { return normalizeOrder(await http.post('/api/v1/orders/' + encodeURIComponent(id) + '/confirm/', {})) }
