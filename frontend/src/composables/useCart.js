/**
 * 轻量购物车状态（模块级 reactive，不依赖 pinia）。
 *
 * 说明：本轮首页初版仅需“加购 + 顶部角标数量”的本地演示能力，
 * 为保持依赖精简暂未安装 pinia；后续购物车/订单模块复杂化时再评估引入。
 *
 * TODO(对接 Django)：登录后购物车应由服务端存储，
 * 届时在 src/api/cart.js 中封装 getCart / addToCart / updateCartItem 等接口，
 * 并将本 composable 的本地状态与服务端数据合并。
 */
import { reactive, computed } from 'vue'

const STORAGE_KEY = 'takeaway_cart'

function loadCart() {
  try {
    return JSON.parse(localStorage.getItem(STORAGE_KEY)) || []
  } catch {
    return []
  }
}

const state = reactive({
  items: loadCart()
})

function persist() {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(state.items))
}

export function useCart() {
  const totalCount = computed(() =>
    state.items.reduce((sum, item) => sum + item.quantity, 0)
  )

  const totalPrice = computed(() =>
    state.items
      .reduce((sum, item) => sum + item.price * item.quantity, 0)
      .toFixed(2)
  )

  function addItem(dish, quantity = 1) {
    const found = state.items.find((item) => item.dishId === dish.id)
    if (found) {
      found.quantity += quantity
    } else {
      state.items.push({
        dishId: dish.id,
        name: dish.name,
        emoji: dish.emoji,
        color: dish.color,
        price: dish.price,
        quantity
      })
    }
    persist()
  }

  /** 修改某菜品数量（Day3 购物车页使用）；数量 <= 0 时移除该条目 */
  function updateQuantity(dishId, quantity) {
    const found = state.items.find((item) => item.dishId === dishId)
    if (!found) return
    const next = Number(quantity)
    if (!Number.isFinite(next) || next <= 0) {
      removeItem(dishId)
      return
    }
    found.quantity = Math.min(99, Math.floor(next))
    persist()
  }

  /** 删除购物车中的某一道菜（Day3 购物车页使用） */
  function removeItem(dishId) {
    const index = state.items.findIndex((item) => item.dishId === dishId)
    if (index !== -1) {
      state.items.splice(index, 1)
      persist()
    }
  }

  function clearCart() {
    state.items.splice(0, state.items.length)
    persist()
  }

  return { state, totalCount, totalPrice, addItem, updateQuantity, removeItem, clearCart }
}
