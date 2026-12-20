<template>
  <div class="page-container">
    <div class="page-header">
      <h2>预算</h2>
      <el-button type="primary" :icon="Plus" @click="openDialog()">新增预算</el-button>
    </div>
    <el-card v-loading="loading">
      <el-table :data="list" border stripe>
        <el-table-column prop="year" label="年" width="80" />
        <el-table-column prop="month" label="月" width="80" />
        <el-table-column label="分类" min-width="120">
          <template #default="{ row }">{{ categoryName(row.category_id) }}</template>
        </el-table-column>
        <el-table-column prop="amount" label="预算（元）" width="120" align="right">
          <template #default="{ row }">{{ formatMoney(row.amount) }}</template>
        </el-table-column>
        <el-table-column prop="spent" label="已花（元）" width="120" align="right">
          <template #default="{ row }">{{ formatMoney(row.spent) }}</template>
        </el-table-column>
        <el-table-column label="执行率" width="120">
          <template #default="{ row }">
            <el-tag :type="row.over_budget ? 'danger' : (row.execution_rate >= (row.alert_threshold || 80) ? 'warning' : 'success')" size="small">
              {{ row.execution_rate }}%
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="160" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" size="small" @click="openDialog(row)">编辑</el-button>
            <el-button link type="danger" size="small" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
      <div v-if="list.length === 0 && !loading" class="empty-state">
        <el-empty description="暂无预算">
          <el-button type="primary" @click="openDialog()">新增预算</el-button>
        </el-empty>
      </div>
    </el-card>
    <el-dialog v-model="dialogVisible" :title="editId ? '编辑预算' : '新增预算'" width="480" destroy-on-close @close="editId = null">
      <el-form ref="formRef" :model="form" :rules="rules" label-position="top">
        <el-form-item label="年份" prop="year">
          <el-input-number v-model="form.year" :min="2020" :max="2100" style="width: 100%" />
        </el-form-item>
        <el-form-item label="月份" prop="month">
          <el-input-number v-model="form.month" :min="1" :max="12" style="width: 100%" />
        </el-form-item>
        <el-form-item label="分类（选填为总预算）">
          <el-select v-model="form.category_id" placeholder="不选则总预算" clearable filterable style="width: 100%">
            <el-option v-for="c in expenseCategories" :key="c.id" :label="c.name" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="预算金额（元）" prop="amount">
          <el-input-number v-model="form.amount" :min="0" :precision="2" style="width: 100%" />
        </el-form-item>
        <el-form-item label="预警阈值（%）">
          <el-input-number v-model="form.alert_threshold" :min="0" :max="100" style="width: 100%" />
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
import { getBudgetList, getBudget, createBudget, updateBudget, deleteBudget } from '@/api/budgets'
import { getCategoryList } from '@/api/accounts'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'

const loading = ref(false)
const list = ref([])
const categories = ref([])
const expenseCategories = ref([])
const dialogVisible = ref(false)
const editId = ref(null)
const submitLoading = ref(false)
const formRef = ref(null)
const form = reactive({
  year: new Date().getFullYear(),
  month: new Date().getMonth() + 1,
  category_id: null,
  amount: null,
  alert_threshold: 80,
})
const rules = {
  year: [{ required: true, message: '请选择年份', trigger: 'blur' }],
  month: [{ required: true, message: '请选择月份', trigger: 'blur' }],
  amount: [{ required: true, message: '请输入预算金额', trigger: 'blur' }],
}

function categoryName(id) {
  if (!id) return '总预算'
  const c = categories.value.find((x) => x.id === id)
  return c?.name || `#${id}`
}

async function fetchList() {
  loading.value = true
  try {
    const res = await getBudgetList({ page_size: 100 })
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
    form.year = row.year
    form.month = row.month
    form.category_id = row.category_id ?? null
    form.amount = Number(row.amount) || 0
    form.alert_threshold = row.alert_threshold ?? 80
  } else {
    editId.value = null
    form.year = new Date().getFullYear()
    form.month = new Date().getMonth() + 1
    form.category_id = null
    form.amount = null
    form.alert_threshold = 80
  }
  dialogVisible.value = true
}

async function submit() {
  await formRef.value?.validate().catch(() => {})
  submitLoading.value = true
  try {
    if (editId.value) {
      await updateBudget(editId.value, {
        year: form.year,
        month: form.month,
        category_id: form.category_id,
        amount: form.amount,
        alert_threshold: form.alert_threshold,
      })
      ElMessage.success('更新成功')
    } else {
      await createBudget({
        year: form.year,
        month: form.month,
        category_id: form.category_id,
        amount: form.amount,
        alert_threshold: form.alert_threshold,
      })
      ElMessage.success('创建成功')
    }
    dialogVisible.value = false
    fetchList()
  } finally {
    submitLoading.value = false
  }
}

function handleDelete(row) {
  ElMessageBox.confirm('确认删除该预算？', '确认删除', {
    confirmButtonText: '删除',
    cancelButtonText: '取消',
    type: 'warning',
    confirmButtonClass: 'el-button--danger',
  })
    .then(async () => {
      await deleteBudget(row.id)
      ElMessage.success('已删除')
      fetchList()
    })
    .catch(() => {})
}

onMounted(async () => {
  const res = await getCategoryList({ type: 'expense', page_size: 200 })
  expenseCategories.value = res?.data?.list ?? res?.data ?? []
  categories.value = expenseCategories.value
  if (!Array.isArray(categories.value)) categories.value = []
  fetchList()
})
</script>
