<template>
  <div class="page-container">
    <div class="page-header">
      <h2>{{ isEdit ? '编辑流水' : '记一笔' }}</h2>
      <el-button @click="$router.push('/transactions')">返回流水</el-button>
    </div>
    <el-card class="form-card">
      <el-form ref="formRef" :model="form" :rules="rules" label-position="top" style="max-width: 520px">
        <el-form-item label="类型" prop="transaction_type">
          <el-radio-group v-model="form.transaction_type">
            <el-radio value="expense">支出</el-radio>
            <el-radio value="income">收入</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="账户" prop="account_id">
          <el-select v-model="form.account_id" placeholder="请选择账户" filterable style="width: 100%">
            <el-option v-for="a in accounts" :key="a.id" :label="a.name" :value="a.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="分类" prop="category_id">
          <el-select v-model="form.category_id" placeholder="请选择分类" filterable style="width: 100%">
            <el-option v-for="c in categories" :key="c.id" :label="c.name" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="金额（元）" prop="amount">
          <el-input-number v-model="form.amount" :min="0.01" :precision="2" style="width: 100%" />
        </el-form-item>
        <el-form-item label="日期" prop="transaction_date">
          <el-date-picker v-model="form.transaction_date" type="date" value-format="YYYY-MM-DD" style="width: 100%" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="form.note" type="textarea" :rows="3" placeholder="选填" maxlength="500" show-word-limit />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="loading" @click="submit">{{ isEdit ? '保存' : '记一笔' }}</el-button>
          <el-button @click="$router.push('/transactions')">取消</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, computed, watch, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getTransactionList, getTransaction, createTransaction, updateTransaction } from '@/api/transactions'
import { getAccountList, getCategoryList } from '@/api/accounts'
import { ElMessage } from 'element-plus'

const route = useRoute()
const router = useRouter()
const formRef = ref(null)
const loading = ref(false)
const accounts = ref([])
const categories = ref([])
const form = reactive({
  transaction_type: 'expense',
  account_id: null,
  category_id: null,
  amount: null,
  transaction_date: new Date().toISOString().slice(0, 10),
  note: '',
})
const rules = {
  account_id: [{ required: true, message: '请选择账户', trigger: 'change' }],
  category_id: [{ required: true, message: '请选择分类', trigger: 'change' }],
  amount: [{ required: true, message: '请输入金额', trigger: 'blur' }],
  transaction_date: [{ required: true, message: '请选择日期', trigger: 'change' }],
}

const editId = computed(() => route.query.id ? Number(route.query.id) : null)
const isEdit = computed(() => !!editId.value)

watch(
  () => form.transaction_type,
  (type) => {
    loadCategories(type)
  },
  { immediate: true }
)

async function loadCategories(type) {
  const res = await getCategoryList({ type: type || form.transaction_type, page_size: 100 })
  categories.value = res?.data?.list ?? res?.data ?? []
  if (!Array.isArray(categories.value)) categories.value = []
  if (editId.value) return
  form.category_id = null
}

onMounted(async () => {
  const [accRes, catRes] = await Promise.all([getAccountList(), getCategoryList({ type: form.transaction_type, page_size: 100 })])
  accounts.value = accRes?.data?.list ?? accRes?.data ?? []
  if (!Array.isArray(accounts.value)) accounts.value = []
  categories.value = catRes?.data?.list ?? catRes?.data ?? []
  if (!Array.isArray(categories.value)) categories.value = []
  if (editId.value) {
    const res = await getTransaction(editId.value)
    const d = res?.data
    if (d) {
      form.transaction_type = d.transaction_type || 'expense'
      form.account_id = d.account_id
      form.category_id = d.category_id
      form.amount = Number(d.amount) || 0
      form.transaction_date = (d.transaction_date || '').slice(0, 10)
      form.note = d.note || ''
      loadCategories(form.transaction_type)
    }
  }
})

async function submit() {
  await formRef.value?.validate().catch(() => {})
  loading.value = true
  try {
    if (editId.value) {
      await updateTransaction(editId.value, {
        account_id: form.account_id,
        category_id: form.category_id,
        amount: form.amount,
        transaction_date: form.transaction_date,
        transaction_type: form.transaction_type,
        note: form.note,
      })
      ElMessage.success('保存成功')
    } else {
      await createTransaction({
        account_id: form.account_id,
        category_id: form.category_id,
        amount: form.amount,
        transaction_date: form.transaction_date,
        transaction_type: form.transaction_type,
        note: form.note,
      })
      ElMessage.success('已记一笔')
    }
    router.push('/transactions')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.form-card { max-width: 600px; }
</style>
