<template>
  <div class="page-container">
    <div class="page-header">
      <h2>分类</h2>
      <el-button type="primary" :icon="Plus" @click="openDialog()">新增分类</el-button>
    </div>
    <el-tabs v-model="activeType">
      <el-tab-pane label="支出分类" name="expense" />
      <el-tab-pane label="收入分类" name="income" />
    </el-tabs>
    <el-card v-loading="loading">
      <el-table :data="list" border stripe>
        <el-table-column prop="name" label="名称" min-width="160" />
        <el-table-column prop="category_type" label="类型" width="100">
          <template #default="{ row }">
            <el-tag :type="row.category_type === 'income' ? 'success' : 'warning'" size="small">
              {{ row.category_type === 'income' ? '收入' : '支出' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="180" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" size="small" @click="openDialog(row)">编辑</el-button>
            <el-button link type="danger" size="small" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
      <div v-if="list.length === 0 && !loading" class="empty-state">
        <el-empty :description="`暂无${activeType === 'income' ? '收入' : '支出'}分类`">
          <el-button type="primary" @click="openDialog()">新增分类</el-button>
        </el-empty>
      </div>
    </el-card>
    <el-dialog v-model="dialogVisible" :title="editId ? '编辑分类' : '新增分类'" width="440" destroy-on-close @close="editId = null">
      <el-form ref="formRef" :model="form" :rules="rules" label-position="top">
        <el-form-item label="名称" prop="name">
          <el-input v-model="form.name" placeholder="分类名称" maxlength="64" show-word-limit />
        </el-form-item>
        <el-form-item v-if="!editId" label="类型" prop="category_type">
          <el-radio-group v-model="form.category_type">
            <el-radio value="expense">支出</el-radio>
            <el-radio value="income">收入</el-radio>
          </el-radio-group>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitLoading" @click="submit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, watch, onMounted } from 'vue'
import { getCategoryList, createCategory, updateCategory, deleteCategory } from '@/api/accounts'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'

const activeType = ref('expense')
const loading = ref(false)
const list = ref([])
const dialogVisible = ref(false)
const editId = ref(null)
const submitLoading = ref(false)
const formRef = ref(null)
const form = reactive({ name: '', category_type: 'expense' })
const rules = { name: [{ required: true, message: '请输入分类名称', trigger: 'blur' }] }

async function fetchList() {
  loading.value = true
  try {
    const res = await getCategoryList({ type: activeType.value, page_size: 100 })
    list.value = res?.data?.list ?? res?.data ?? []
    if (!Array.isArray(list.value)) list.value = []
  } finally {
    loading.value = false
  }
}

watch(activeType, () => fetchList())

function openDialog(row) {
  if (row) {
    editId.value = row.id
    form.name = row.name ?? ''
    form.category_type = row.category_type ?? 'expense'
  } else {
    editId.value = null
    form.name = ''
    form.category_type = activeType.value
  }
  dialogVisible.value = true
}

async function submit() {
  await formRef.value?.validate().catch(() => {})
  submitLoading.value = true
  try {
    if (editId.value) {
      await updateCategory(editId.value, { name: form.name })
      ElMessage.success('更新成功')
    } else {
      await createCategory({ name: form.name, category_type: form.category_type })
      ElMessage.success('创建成功')
    }
    dialogVisible.value = false
    fetchList()
  } finally {
    submitLoading.value = false
  }
}

function handleDelete(row) {
  ElMessageBox.confirm('删除后该分类下的流水将无法恢复分类信息，确认删除？', '确认删除', {
    confirmButtonText: '删除',
    cancelButtonText: '取消',
    type: 'warning',
    confirmButtonClass: 'el-button--danger',
  })
    .then(async () => {
      await deleteCategory(row.id)
      ElMessage.success('已删除')
      fetchList()
    })
    .catch(() => {})
}

onMounted(() => fetchList())
</script>
