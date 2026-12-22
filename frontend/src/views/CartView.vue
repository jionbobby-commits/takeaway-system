<script setup>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useCart } from '@/composables/useCart'
import { createOrder } from '@/api/order'
import { errorText } from '@/api/request'
import { getUser, getCurrentUser } from '@/api/userAuth'
import { STATIC_DEMO } from '@/config/runtime'
const router = useRouter()
const { state, totalPrice, totalCount, updateQuantity, removeItem, clearCart } = useCart()
const showCheckout = ref(false); const recipient = ref(''); const phone = ref(''); const address = ref(''); const remark = ref(''); const checkoutError = ref(''); const submitting = ref(false)
const user = computed(() => getUser())
function changeQty(item, delta) { updateQuantity(item.dishId, item.quantity + delta) }
function onRemove(item) { if (window.confirm('确定从购物车删除「' + item.name + '」吗？')) removeItem(item.dishId) }
function onClear() { if (window.confirm('确定清空购物车中的全部商品吗？')) clearCart() }
async function openCheckout() {
  if (STATIC_DEMO || state.items.length === 0) return
  checkoutError.value = ''
  try { const current = await getCurrentUser(); if (!current) throw new Error('未登录') }
  catch (error) { router.push({ path: '/login', query: { redirect: '/cart' } }); return }
  showCheckout.value = true
}
function closeCheckout() { if (!submitting.value) showCheckout.value = false }
function goLogin() { showCheckout.value = false; router.push({ path: '/login', query: { redirect: '/cart' } }) }
async function confirmCheckout() {
  checkoutError.value = ''
  if (!recipient.value.trim()) return (checkoutError.value = '请填写收货人姓名')
  if (!phone.value.trim()) return (checkoutError.value = '请填写收货电话')
  if (!address.value.trim()) return (checkoutError.value = '请填写收货地址')
  submitting.value = true
  try {
    const order = await createOrder({ items: state.items.map((item) => ({ dishId: item.dishId, quantity: Number(item.quantity) })), recipient: recipient.value, phone: phone.value, address: address.value, remark: remark.value })
    clearCart(); showCheckout.value = false; router.push({ path: '/orders/' + order.id, query: { created: '1' } })
  } catch (error) { checkoutError.value = errorText(error) }
  finally { submitting.value = false }
}
</script>
<template>
  <div class="cart-page"><main class="page-main">
    <div class="page-head"><h1>🛒 购物车</h1><span class="page-sub">{{ STATIC_DEMO ? "共 " + totalCount + " 件商品 · 静态展示仅支持本机预览，不会提交订单或连接数据库" : "共 " + totalCount + " 件商品 · 购物车保存在当前浏览器，登录后可提交真实订单" }}</span></div>
    <div v-if="state.items.length === 0" class="cart-empty"><div class="cart-empty-emoji">🛒</div><p>购物车还是空的，去挑选美味菜品吧～</p><button class="admin-btn-primary" @click="router.push('/')">去首页逛逛</button></div>
    <div v-else class="cart-layout"><section class="cart-list">
      <div v-for="item in state.items" :key="item.dishId" class="cart-item"><div class="cart-item-thumb" :style="{ background: item.color || '#ffe3d3' }"><span aria-hidden="true">{{ item.emoji || '🍽️' }}</span></div><div class="cart-item-info"><router-link :to="{ name: 'dish-detail', params: { id: item.dishId } }" class="cart-item-name">{{ item.name }}</router-link><div class="cart-item-price">¥{{ Number(item.price).toFixed(2) }}</div></div><div class="cart-item-ops"><div class="qty-stepper" role="group" aria-label="数量选择"><button type="button" :disabled="item.quantity <= 1" @click="changeQty(item, -1)">−</button><span class="qty-num">{{ item.quantity }}</span><button type="button" :disabled="item.quantity >= 99" @click="changeQty(item, 1)">＋</button></div><div class="cart-item-subtotal">¥{{ (Number(item.price) * item.quantity).toFixed(2) }}</div><button class="cart-remove" @click="onRemove(item)">删除</button></div></div>
      <div class="cart-list-foot"><button class="admin-btn-ghost" @click="onClear">清空购物车</button><router-link to="/" class="cart-continue">继续点餐 →</router-link></div></section>
      <aside class="cart-summary"><h2>订单合计</h2><div class="summary-row"><span>商品件数</span><span>{{ totalCount }} 件</span></div><div class="summary-row"><span>参考金额</span><span>¥{{ totalPrice }}</span></div><div class="summary-row summary-total"><span>合计</span><strong>¥{{ totalPrice }}</strong></div><button class="cart-checkout-btn" :disabled="STATIC_DEMO" @click="openCheckout">{{ STATIC_DEMO ? "静态展示 · 不可下单" : "去结算" }}</button><p class="summary-note">{{ STATIC_DEMO ? "当前为 GitHub Pages 静态展示。购物车只保存在你的浏览器，本页不会向服务器提交订单；请在本地完整版体验真实下单。" : "以上为本地购物车预览。最终金额以 Django 按当前菜品价重新计算的结果为准；这里不是支付页面，也不提供在线支付。" }}</p></aside>
    </div>
  </main>
  <div v-if="showCheckout" class="modal-mask" @click.self="closeCheckout"><div class="modal-card cart-modal" role="dialog" aria-modal="true" aria-label="确认订单">
    <h3>确认订单</h3><div class="modal-order-items"><div v-for="item in state.items" :key="item.dishId" class="modal-item-row"><span>{{ item.name }} × {{ item.quantity }}</span><span>¥{{ (Number(item.price) * item.quantity).toFixed(2) }}</span></div></div>
    <label class="modal-field"><span>收货人</span><input v-model="recipient" type="text" maxlength="50" placeholder="请输入收货人姓名" :disabled="submitting" /></label>
    <label class="modal-field"><span>联系电话</span><input v-model="phone" type="text" maxlength="20" placeholder="请输入联系电话" :disabled="submitting" /></label>
    <label class="modal-field"><span>收货地址</span><input v-model="address" type="text" maxlength="255" placeholder="请输入完整收货地址" :disabled="submitting" /></label>
    <label class="modal-field"><span>订单备注</span><input v-model="remark" type="text" maxlength="500" placeholder="选填，如：少放辣" :disabled="submitting" /></label>
    <div class="modal-total">参考合计：<strong>¥{{ totalPrice }}</strong></div><p v-if="checkoutError" class="login-error" role="alert">⚠️ {{ checkoutError }}</p><p class="modal-mock-note">提交时只发送菜品 ID、数量和收货信息。订单号、总价、状态和所属用户由 Django 生成；本次为到店/校园演示下单，不接入在线支付。</p>
    <div class="modal-actions"><button class="admin-btn-ghost" :disabled="submitting" @click="closeCheckout">取消</button><button class="admin-btn-primary" :disabled="submitting" @click="confirmCheckout">{{ submitting ? '提交中…' : '确认下单' }}</button></div>
  </div></div>
  </div>
</template>
