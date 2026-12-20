<template>
  <div class="page-container">
    <div class="page-header">
      <h2>账户</h2>
      <div class="actions">
        <el-button type="primary" :icon="Plus" @click="openDialog()">新增账户</el-button>
        <el-button :icon="RefreshRight" @click="router.push('/accounts/transfer')">转账</el-button>
      </div>
    </div>
    <el-card v-loading="loading">
      <el-table :data="list" border stripe>
        <el-table-column prop="name" label="账户名称" min-width="120" />
        <el-table-column prop="balance" label="余额（元）" width="140" align="right">
          <template #default="{ row }">{{ formatMoney(row.balance) }}</template>
        </el-table-column>
        <el-table-column prop="is_active" label="状态" width="90">
          <template #default="{ row }">
            <el-tag :type="row.is_active ? 'success' : 'info'" size="small">
              {{ row.is_active ? '启用' : '停用' }}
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
        <el-empty description="暂无账户，去添加第一个账户">
          <el-button type="primary" @click="openDialog()">新增账户</el-button>
        </el-empty>
      </div>
    </el-card>
    <el-dialog v-model="dialogVisible" :title="editId ? '编辑账户' : '新增账户'" width="480" destroy-on-close @close="editId = null">
      <el-form ref="formRef" :model="form" :rules="rules" label-position="top">
        <el-form-item label="账户名称" prop="name">
          <el-input v-model="form.name" placeholder="如：工资卡" maxlength="32" show-word-limit />
        </el-form-item>
        <el-form-item v-if="!editId" label="初始余额（元）" prop="initial_balance">
          <el-input-number v-model="form.initial_balance" :min="0" :precision="2" style="width: 100%" />
        </el-form-item>
        <el-form-item v-if="editId" label="启用">
          <el-switch v-model="form.is_active" />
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
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getAccountList, createAccount, updateAccount, deleteAccount } from '@/api/accounts'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, RefreshRight } from '@element-plus/icons-vue'

const router = useRouter()

const loading = ref(false)
const list = ref([])
const dialogVisible = ref(false)
const editId = ref(null)
const submitLoading = ref(false)
const formRef = ref(null)
const form = reactive({ name: '', initial_balance: 0, is_active: true })
const rules = {
  name: [{ required: true, message: '请输入账户名称', trigger: 'blur' }],
}

async function fetchList() {
  loading.value = true
  try {
    const res = await getAccountList()
    list.value = res?.data?.list ?? res?.data ?? []
    if (!Array.isArray(list.value)) list.value = []
  } finally {
    loading.value = false
  }
}

function formatMoney(v) {
  const n = Number(v)
  if (Number.isNaN(n)) return '0.00'
  return n.toFixed(2).replace(/\B(?=(\d{3})+(?!\d))/g, ',')
}

function openDialog(row) {
  if (row) {
    editId.value = row.id
    form.name = row.name ?? ''
    form.is_active = row.is_active !== false
  } else {
    editId.value = null
    form.name = ''
    form.initial_balance = 0
    form.is_active = true
  }
  dialogVisible.value = true
}

async function submit() {
  await formRef.value?.validate().catch(() => {})
  submitLoading.value = true
  try {
    if (editId.value) {
      await updateAccount(editId.value, { name: form.name, is_active: form.is_active })
      ElMessage.success('更新成功')
    } else {
      await createAccount({ name: form.name, initial_balance: form.initial_balance })
      ElMessage.success('创建成功')
    }
    dialogVisible.value = false
    fetchList()
  } finally {
    submitLoading.value = false
  }
}

function handleDelete(row) {
  ElMessageBox.confirm('删除后该账户下流水将无法恢复，确认删除？', '确认删除', {
    confirmButtonText: '删除',
    cancelButtonText: '取消',
    type: 'warning',
    confirmButtonClass: 'el-button--danger',
  })
    .then(async () => {
      await deleteAccount(row.id)
      ElMessage.success('已删除')
      fetchList()
    })
    .catch(() => {})
}

onMounted(() => fetchList())
</script>
