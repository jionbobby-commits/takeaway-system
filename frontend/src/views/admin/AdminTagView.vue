<script setup>
import { ref, reactive, onMounted } from 'vue'
import { errorText } from '@/api/request'
import { listTags, listDishes, createTag, updateTag, deleteTag } from '@/api/adminCatalog'

const loading = ref(false)
const saving = ref(false)
const list = ref([])
const usageMap = ref({})
const msg = ref({ type: '', text: '' })
const showModal = ref(false)
const editingId = ref(null)
const form = reactive({ name: '' })

async function allDishes() {
  const rows = []
  for (let page = 1; page <= 1000; page++) {
    const data = await listDishes({ page, pageSize: 100 })
    rows.push(...data.list)
    if (!data.list.length || rows.length >= data.total) break
  }
  return rows
}
async function load() {
  loading.value = true
  try {
    const [tags, dishes] = await Promise.all([listTags(), allDishes()])
    list.value = tags
    const map = {}
    for (const tag of tags) map[tag.id] = dishes.filter((d) => d.tagIds.includes(tag.id)).length
    usageMap.value = map
  } catch (err) { msg.value = { type: 'error', text: errorText(err) } } finally { loading.value = false }
}
function openCreate() {
  editingId.value = null
  msg.value = { type: '', text: '' }
  form.name = ''
  showModal.value = true
}
function openEdit(tag) {
  editingId.value = tag.id
  msg.value = { type: '', text: '' }
  form.name = tag.name
  showModal.value = true
}
function closeModal() { if (!saving.value) showModal.value = false }
async function save() {
  msg.value = { type: '', text: '' }
  const name = form.name.trim()
  if (!name) { msg.value = { type: 'error', text: '请填写标签名称' }; return }
  saving.value = true
  try {
    if (editingId.value) {
      await updateTag(editingId.value, { name })
      msg.value = { type: 'success', text: '标签已更新，已保存到 Django 数据库' }
    } else {
      await createTag({ name })
      msg.value = { type: 'success', text: '标签已新增，已保存到 Django 数据库' }
    }
    showModal.value = false
    await load()
  } catch (err) { msg.value = { type: 'error', text: errorText(err) } } finally { saving.value = false }
}
async function remove(tag) {
  if (!window.confirm('确定删除标签「' + tag.name + '」吗？它会在 ' + (usageMap.value[tag.id] || 0) + ' 道菜品上解除关联，菜品本身仍保留。')) return
  msg.value = { type: '', text: '' }
  try {
    await deleteTag(tag.id)
    msg.value = { type: 'success', text: '已删除标签「' + tag.name + '」，关联菜品的其它数据保留' }
    await load()
  } catch (err) { msg.value = { type: 'error', text: errorText(err) } }
}
onMounted(load)
</script>

<template>
  <div class="crud-page">
    <div class="crud-toolbar">
      <div class="crud-filters">
        <span class="crud-toolbar-tip">共 {{ list.length }} 个标签 · 数据来自 Django 后端，关联菜品数实时统计</span>
      </div>
      <button class="admin-btn-primary" @click="openCreate">＋ 新增标签</button>
    </div>
    <div v-if="msg.text" :class="['crud-msg', msg.type]" role="alert">{{ msg.text }}</div>
    <div class="crud-table-wrap">
      <table class="crud-table">
        <thead><tr><th>ID</th><th>标签名称</th><th>关联菜品</th><th>操作</th></tr></thead>
        <tbody>
          <tr v-if="loading"><td colspan="4" class="crud-empty">加载中…</td></tr>
          <tr v-else-if="list.length === 0"><td colspan="4" class="crud-empty">暂无标签，点击右上角新增</td></tr>
          <tr v-for="tag in list" :key="tag.id">
            <td>#{{ tag.id }}</td>
            <td><span class="tag-pill">{{ tag.name }}</span></td>
            <td>{{ usageMap[tag.id] || 0 }} 道</td>
            <td><div class="crud-row-actions">
              <button class="btn-sm btn-edit" @click="openEdit(tag)">编辑</button>
              <button class="btn-sm btn-delete" @click="remove(tag)">删除</button>
            </div></td>
          </tr>
        </tbody>
      </table>
    </div>
    <p class="crud-mock-note">可编辑字段只有标签名称。删除标签会自动解除它与菜品的多对多关联，不会删除菜品；标签没有单独的颜色或启停字段，页面不保存这类假数据。新建或编辑菜品时可以从真实标签列表里多选关联。</p>
    <div v-if="showModal" class="modal-mask" @click.self="closeModal">
      <div class="modal-card crud-modal" role="dialog" aria-modal="true">
        <h3>{{ editingId ? '编辑标签' : '新增标签' }}</h3>
        <div class="crud-form-grid">
          <label class="modal-field"><span>标签名称 *</span><input v-model="form.name" type="text" maxlength="50" placeholder="如：招牌" :disabled="saving" @keyup.enter="save" /></label>
        </div>
        <div class="modal-actions">
          <button class="admin-btn-ghost" :disabled="saving" @click="closeModal">取消</button>
          <button class="admin-btn-primary" :disabled="saving" @click="save">{{ saving ? '保存中…' : '保存' }}</button>
        </div>
      </div>
    </div>
  </div>
</template>
