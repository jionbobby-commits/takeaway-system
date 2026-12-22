<script setup>
import { ref, computed, onMounted, onBeforeUnmount, watch } from 'vue'
import CategoryBar from '@/components/CategoryBar.vue'
import DishCard from '@/components/DishCard.vue'
import { getCategories, getDishList } from '@/api/dish'
import { errorText } from '@/api/request'
import { useCart } from '@/composables/useCart'
import { useSearch } from '@/composables/useSearch'
import { STATIC_DEMO } from '@/config/runtime'

const { addItem } = useCart()
const { keyword } = useSearch()
const categories = ref([])
const dishes = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = 12
const loading = ref(true)
const errorMsg = ref('')
const activeCategory = ref(0)
const sort = ref('default')
const categoryList = computed(() => [{ id: 0, name: '全部', emoji: '✨' }, ...categories.value])
let requestSeq = 0
let timer = null

async function loadDishes() {
  const seq = ++requestSeq
  loading.value = true
  errorMsg.value = ''
  try {
    const result = await getDishList({ page: page.value, pageSize, isAvailable: true, categoryId: activeCategory.value || undefined, keyword: keyword.value.trim() || undefined, sort: sort.value })
    if (seq !== requestSeq) return
    dishes.value = result.list
    total.value = result.total
  } catch (error) { if (seq === requestSeq) errorMsg.value = errorText(error) }
  finally { if (seq === requestSeq) loading.value = false }
}
function selectCategory(id) { activeCategory.value = id }
function changePage(next) { if (next < 1 || (next - 1) * pageSize >= total.value) return; page.value = next; loadDishes() }
watch([activeCategory, sort], () => { clearTimeout(timer); timer = setTimeout(() => { page.value = 1; loadDishes() }, 0) })
watch(keyword, () => { clearTimeout(timer); timer = setTimeout(() => { page.value = 1; loadDishes() }, 280) })
onMounted(async () => {
  try { categories.value = await getCategories() } catch (error) { errorMsg.value = '分类加载失败：' + errorText(error) }
  await loadDishes()
})
onBeforeUnmount(() => clearTimeout(timer))
function onAddToCart(dish) { if (dish.isAvailable) addItem(dish) }
</script>

<template>
  <div class="home-page"><main class="page-main">
    <section class="hero"><div class="hero-text"><h1>美味外卖，送到家</h1><p v-if="STATIC_DEMO">GitHub Pages 只读演示：菜单来自随构建发布的种子快照，不是线上实时数据；可浏览、搜索、查看详情并在本机预览购物车。</p><p v-else>真实菜单来自 Django + SQLite；登录后可提交订单，管理员可维护菜品。</p></div><div class="hero-emoji" aria-hidden="true">🍱</div></section>
    <CategoryBar :categories="categoryList" :active-id="activeCategory" @select="selectCategory" />
    <section class="dish-section">
      <div class="section-head"><h2>菜品展示 <small>共 {{ total }} 道在售菜品</small></h2>
        <div class="sort-bar" role="group" aria-label="排序方式">
          <button :class="{ active: sort === 'default' }" @click="sort = 'default'">综合</button>
          <button :class="{ active: sort === 'price_asc' }" @click="sort = 'price_asc'">价格↑</button>
          <button :class="{ active: sort === 'price_desc' }" @click="sort = 'price_desc'">价格↓</button>
        </div>
      </div>
      <div v-if="loading" class="state-tip">菜品加载中…</div>
      <div v-else-if="errorMsg" class="state-tip error">菜品加载失败：{{ errorMsg }}</div>
      <div v-else-if="dishes.length === 0" class="state-tip">没有找到相关菜品，换个关键词或分类试试～</div>
      <div v-else class="dish-grid"><DishCard v-for="dish in dishes" :key="dish.id" :dish="dish" @add="onAddToCart" /></div>
      <div v-if="total > pageSize" class="sort-bar" style="justify-content:center; margin-top:24px"><button :disabled="page <= 1" @click="changePage(page - 1)">上一页</button><span class="state-tip" style="padding:8px">第 {{ page }} / {{ Math.ceil(total / pageSize) }} 页</span><button :disabled="page * pageSize >= total" @click="changePage(page + 1)">下一页</button></div>
    </section>
  </main></div>
</template>
