<script setup>
import { ref, reactive, watch, onMounted } from 'vue'
import { errorText } from '@/api/request'
import { listDishes, listCategories, listTags, createDish, updateDish, deleteDish, setDishStatus } from '@/api/adminCatalog'

const loading = ref(false)
const saving = ref(false)
const busy = ref('')
const list = ref([])
const categories = ref([])
const tags = ref([])
const keyword = ref('')
const categoryFilter = ref('')
const availabilityFilter = ref('')
const page = ref(1)
const pageSize = 10
const total = ref(0)
const msg = ref({ type: '', text: '' })
const showModal = ref(false)
const editingId = ref(null)
const form = reactive({ name: '', categoryId: '', price: '', description: '', image: '', tagIds: [], isAvailable: true })

function resetForm() {
  form.name = ''
  form.categoryId = ''
  form.price = ''
  form.description = ''
  form.image = ''
  form.tagIds = []
  form.isAvailable = true
}
async function loadOptions() {
  const [cats, tagList] = await Promise.all([listCategories(), listTags()])
  categories.value = cats
  tags.value = tagList
}
async function load() {
  loading.value = true
  try {
    const params = { page: page.value, pageSize }
    if (keyword.value.trim()) params.keyword = keyword.value.trim()
    if (categoryFilter.value !== '') params.categoryId = categoryFilter.value
    if (availabilityFilter.value !== '') params.isAvailable = availabilityFilter.value === 'on'
    const data = await listDishes(params)
    list.value = data.list
    total.value = data.total
  } catch (err) { msg.value = { type: 'error', text: errorText(err) } } finally { loading.value = false }
}
function search() { page.value = 1; load() }
function resetFilters() { keyword.value = ''; categoryFilter.value = ''; availabilityFilter.value = ''; page.value = 1; load() }
function goPage(next) { if (next < 1 || (next - 1) * pageSize >= total.value) return; page.value = next; load() }
watch([categoryFilter, availabilityFilter], () => { page.value = 1; load() })

function openCreate() {
  editingId.value = null
  msg.value = { type: '', text: '' }
  resetForm()
  showModal.value = true
}
function openEdit(dish) {
  editingId.value = dish.id
  msg.value = { type: '', text: '' }
  form.name = dish.name
  form.categoryId = dish.categoryId ?? ''
  form.price = dish.price
  form.description = dish.description || ''
  form.image = dish.image || ''
  form.tagIds = [...dish.tagIds]
  form.isAvailable = dish.isAvailable
  showModal.value = true
}
function closeModal() { if (!saving.value) showModal.value = false }
function validate() {
  if (!form.name.trim()) return '请填写菜品名称'
  if (form.name.trim().length > 100) return '菜品名称不能超过 100 个字符'
  const price = String(form.price).trim()
  if (!/^(0|[1-9][0-9]*)(\.[0-9]{1,2})?$/.test(price) || Number(price) >= 1000000) return '价格应为 0 到 999999.99 之间、最多两位小数的非负数'
  if (form.description.trim().length > 2000) return '菜品介绍不能超过 2000 个字符'
  if (form.image.trim().length > 255) return '图片地址不能超过 255 个字符'
  return ''
}
async function save() {
  msg.value = { type: '', text: '' }
  const problem = validate()
  if (problem) { msg.value = { type: 'error', text: problem }; return }
  const payload = {
    name: form.name.trim(),
    price: String(form.price).trim(),
    categoryId: form.categoryId === '' ? null : Number(form.categoryId),
    description: form.description.trim(),
    image: form.image.trim(),
    isAvailable: !!form.isAvailable,
    tagIds: [...form.tagIds]
  }
  saving.value = true
  try {
    if (editingId.value) {
      await updateDish(editingId.value, payload)
      msg.value = { type: 'success', text: '菜品已更新，已保存到 Django 数据库' }
    } else {
      await createDish(payload)
      msg.value = { type: 'success', text: '菜品已新增，已保存到 Django 数据库' }
    }
    showModal.value = false
    if (!editingId.value) page.value = 1
    await load()
  } catch (err) { msg.value = { type: 'error', text: errorText(err) } } finally { saving.value = false }
}
async function remove(dish) {
  if (!window.confirm('确定删除菜品「' + dish.name + '」吗？若它已被订单引用，后端会拒绝删除，此时请改为下架。')) return
  msg.value = { type: '', text: '' }
  busy.value = 'delete-' + dish.id
  try {
    await deleteDish(dish.id)
    if (list.value.length === 1 && page.value > 1) page.value--
    msg.value = { type: 'success', text: '已删除菜品「' + dish.name + '」' }
    await load()
  } catch (err) { msg.value = { type: 'error', text: errorText(err) } } finally { busy.value = '' }
}
async function toggleStatus(dish) {
  const next = !dish.isAvailable
  msg.value = { type: '', text: '' }
  busy.value = 'toggle-' + dish.id
  try {
    await setDishStatus(dish.id, next)
    msg.value = { type: 'success', text: '「' + dish.name + '」已' + (next ? '上架' : '下架') + '，公开列表已同步' }
    await load()
  } catch (err) { msg.value = { type: 'error', text: errorText(err) } } finally { busy.value = '' }
}
onMounted(async () => {
  try { await loadOptions() } catch (err) { msg.value = { type: 'error', text: errorText(err) } }
  await load()
})
</script>

<template>
  <div class="crud-page">
    <div class="crud-toolbar">
      <div class="crud-filters">
        <input v-model="keyword" class="crud-search" type="text" maxlength="100" placeholder="搜索菜品名称或介绍" @keyup.enter="search" />
        <select v-model="categoryFilter" class="crud-select" aria-label="按分类筛选">
          <option value="">全部分类</option>
          <option v-for="c in categories" :key="c.id" :value="String(c.id)">{{ c.name }}</option>
        </select>
        <select v-model="availabilityFilter" class="crud-select" aria-label="按上架状态筛选">
          <option value="">全部状态</option><option value="on">已上架</option><option value="off">已下架</option>
        </select>
        <button class="admin-btn-ghost" @click="search">查询</button>
        <button class="admin-btn-ghost" @click="resetFilters">重置</button>
      </div>
      <button class="admin-btn-primary" @click="openCreate">＋ 新增菜品</button>
    </div>
    <div v-if="msg.text" :class="['crud-msg', msg.type]" role="alert">{{ msg.text }}</div>
    <div class="crud-table-wrap">
      <table class="crud-table">
        <thead><tr><th>菜品</th><th>分类</th><th>价格</th><th>标签</th><th>状态</th><th>操作</th></tr></thead>
        <tbody>
          <tr v-if="loading"><td colspan="6" class="crud-empty">加载中…</td></tr>
          <tr v-else-if="list.length === 0"><td colspan="6" class="crud-empty">没有符合条件的菜品，可调整筛选或新增菜品</td></tr>
          <tr v-for="dish in list" :key="dish.id">
            <td><div class="crud-dish-cell">
              <span class="crud-dish-thumb" :style="{ background: dish.color }">{{ dish.emoji }}</span>
              <div><div class="crud-dish-name">{{ dish.name }} <span class="crud-toolbar-tip">#{{ dish.id }}</span></div><div class="crud-dish-desc">{{ dish.description || '暂无介绍' }}</div></div>
            </div></td>
            <td>{{ dish.categoryName }}</td>
            <td><div class="crud-price">¥{{ Number(dish.price).toFixed(2) }}</div></td>
            <td><template v-if="dish.tags.length"><span v-for="tag in dish.tags" :key="tag" class="tag-pill" style="margin:2px">{{ tag }}</span></template><span v-else>—</span></td>
            <td><span :class="['status-pill', dish.isAvailable ? 'st-on' : 'st-off']">{{ dish.isAvailable ? '已上架' : '已下架' }}</span></td>
            <td><div class="crud-row-actions">
              <button class="btn-sm btn-edit" @click="openEdit(dish)">编辑</button>
              <button class="btn-sm btn-toggle" :disabled="busy === 'toggle-' + dish.id" @click="toggleStatus(dish)">{{ dish.isAvailable ? '下架' : '上架' }}</button>
              <button class="btn-sm btn-delete" :disabled="busy === 'delete-' + dish.id" @click="remove(dish)">删除</button>
            </div></td>
          </tr>
        </tbody>
      </table>
    </div>
    <div class="crud-toolbar" style="margin-top:12px">
      <span class="crud-toolbar-tip">共 {{ total }} 道菜品 · 第 {{ total ? page : 0 }} / {{ Math.max(1, Math.ceil(total / pageSize)) }} 页 · 数据来自 Django 数据库</span>
      <div class="crud-row-actions"><button class="btn-sm btn-edit" :disabled="page <= 1" @click="goPage(page - 1)">上一页</button><button class="btn-sm btn-edit" :disabled="page * pageSize >= total" @click="goPage(page + 1)">下一页</button></div>
    </div>
    <p class="crud-mock-note">仅编辑真实模型字段：名称、分类、价格、介绍、图片地址、标签（多选）与上架状态。标签从标签管理数据读取，不再支持销量、评分、原价、热度、emoji 或颜色字段；列表的表情/底色只是按 ID 派生的界面装饰。已被订单引用的菜品不能物理删除，请使用“下架”。</p>
    <div v-if="showModal" class="modal-mask" @click.self="closeModal">
      <div class="modal-card crud-modal" role="dialog" aria-modal="true">
        <h3>{{ editingId ? '编辑菜品 #' + editingId : '新增菜品' }}</h3>
        <div class="crud-form-grid">
          <label class="modal-field"><span>菜品名称 *</span><input v-model="form.name" type="text" maxlength="100" placeholder="如：招牌香辣鸡腿堡套餐" :disabled="saving" /></label>
          <label class="modal-field"><span>所属分类（可选）</span><select v-model="form.categoryId" :disabled="saving"><option value="">未分类</option><option v-for="c in categories" :key="c.id" :value="c.id">{{ c.name }}</option></select></label>
          <label class="modal-field"><span>售价（元）*</span><input v-model="form.price" type="text" inputmode="decimal" placeholder="如 29.90" :disabled="saving" /></label>
          <label class="modal-field"><span>上架状态</span><select v-model="form.isAvailable" :disabled="saving"><option :value="true">上架（公开列表可见）</option><option :value="false">下架（管理员仍可见）</option></select></label>
          <label class="modal-field crud-field-full"><span>菜品介绍</span><textarea v-model="form.description" rows="2" maxlength="2000" placeholder="介绍口味、规格等信息（选填，最多 2000 字）" :disabled="saving"></textarea></label>
          <label class="modal-field crud-field-full"><span>图片地址（选填，最多 255 字符）</span><input v-model="form.image" type="text" maxlength="255" placeholder="例如 /images/dish.jpg 或完整 URL；留空时显示装饰图标" :disabled="saving" /></label>
          <div class="modal-field crud-field-full"><span>标签（真实多对多关系，可多选）</span><div v-if="tags.length" class="crud-checks"><label v-for="tag in tags" :key="tag.id" class="crud-check"><input v-model="form.tagIds" type="checkbox" :value="tag.id" :disabled="saving" /> {{ tag.name }}</label></div><span v-else class="crud-toolbar-tip">暂无标签，请先到“标签管理”新建。</span></div>
        </div>
        <div class="modal-actions">
          <button class="admin-btn-ghost" :disabled="saving" @click="closeModal">取消</button>
          <button class="admin-btn-primary" :disabled="saving" @click="save">{{ saving ? '保存中…' : '保存' }}</button>
        </div>
      </div>
    </div>
  </div>
</template>
