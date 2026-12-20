<template>
  <div class="page-container">
    <div class="page-header">
      <h2>流水</h2>
      <div class="actions">
        <el-button type="primary" :icon="Plus" @click="$router.push('/transactions/add')">记一笔</el-button>
      </div>
    </div>
    <div class="search-bar">
      <el-form :model="query" inline>
        <el-form-item label="账户">
          <el-select v-model="query.account_id" placeholder="全部" clearable style="width: 140px">
            <el-option v-for="a in accounts" :key="a.id" :label="a.name" :value="a.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="类型">
          <el-select v-model="query.transaction_type" placeholder="全部" clearable style="width: 100px">
            <el-option label="收入" value="income" />
            <el-option label="支出" value="expense" />
          </el-select>
        </el-form-item>
        <el-form-item label="日期">
          <el-date-picker
            v-model="dateRange"
            type="daterange"
            range-separator="至"
            start-placeholder="开始"
            end-placeholder="结束"
            value-format="YYYY-MM-DD"
            style="width: 240px"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="fetchList(1)">查询</el-button>
          <el-button @click="resetQuery">重置</el-button>
        </el-form-item>
      </el-form>
    </div>
    <el-card v-loading="loading">
      <el-table :data="list" border stripe>
        <el-table-column prop="transaction_date" label="日期" width="120" />
        <el-table-column prop="transaction_type" label="类型" width="90">
          <template #default="{ row }">
            <el-tag :type="row.transaction_type === 'income' ? 'success' : 'danger'" size="small">
              {{ row.transaction_type === 'income' ? '收入' : '支出' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="amount" label="金额" width="120" align="right">
          <template #default="{ row }">
            <span :class="row.transaction_type === 'income' ? 'success' : 'danger'">
              {{ row.transaction_type === 'income' ? '+' : '-' }}{{ formatMoney(row.amount) }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="account_name" label="账户" width="100" />
        <el-table-column prop="category_name" label="分类" min-width="100" />
        <el-table-column prop="note" label="备注" min-width="120" show-overflow-tooltip />
        <el-table-column label="操作" width="160" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" size="small" @click="$router.push(`/transactions/add?id=${row.id}`)">编辑</el-button>
            <el-button link type="danger" size="small" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
      <el-pagination
        v-model:current-page="page"
        v-model:page-size="pageSize"
        :total="total"
        :page-sizes="[10, 20, 50]"
        layout="total, sizes, prev, pager, next"
        style="margin-top: 16px"
        @current-change="fetchList"
        @size-change="fetchList(1)"
      />
      <div v-if="list.length === 0 && !loading" class="empty-state">
        <el-empty description="暂无流水">
          <el-button type="primary" @click="$router.push('/transactions/add')">记一笔</el-button>
        </el-empty>
      </div>
    </el-card>
    <el-dialog v-model="detailVisible" title="流水详情" width="500" destroy-on-close>
      <template v-if="currentRow">
        <p><strong>日期：</strong>{{ currentRow.transaction_date }}</p>
        <p><strong>类型：</strong>{{ currentRow.transaction_type === 'income' ? '收入' : '支出' }}</p>
        <p><strong>金额：</strong>{{ formatMoney(currentRow.amount) }} 元</p>
        <p><strong>账户：</strong>{{ currentRow.account_name }}</p>
        <p><strong>分类：</strong>{{ currentRow.category_name }}</p>
        <p><strong>备注：</strong>{{ currentRow.note || '-' }}</p>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { getTransactionList, deleteTransaction } from '@/api/transactions'
import { getAccountList } from '@/api/accounts'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'

const loading = ref(false)
const list = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(20)
const accounts = ref([])
const query = reactive({
  account_id: null,
  transaction_type: null,
  date_from: null,
  date_to: null,
})
const dateRange = ref(null)
const detailVisible = ref(false)
const currentRow = ref(null)

const queryParams = computed(() => {
  const params = { page: page.value, page_size: pageSize.value }
  if (query.account_id) params.account_id = query.account_id
  if (query.transaction_type) params.transaction_type = query.transaction_type
  if (dateRange.value && dateRange.value.length === 2) {
    params.date_from = dateRange.value[0]
    params.date_to = dateRange.value[1]
  }
  return params
})

async function fetchList(p = page.value) {
  page.value = typeof p === 'number' ? p : page.value
  loading.value = true
  try {
    const res = await getTransactionList(queryParams.value)
    list.value = res?.data?.list ?? res?.data ?? []
    if (!Array.isArray(list.value)) list.value = []
    total.value = res?.data?.total ?? list.value.length
  } finally {
    loading.value = false
  }
}

function resetQuery() {
  query.account_id = null
  query.transaction_type = null
  dateRange.value = null
  fetchList(1)
}

function formatMoney(v) {
  const n = Number(v)
  if (Number.isNaN(n)) return '0.00'
  return n.toFixed(2).replace(/\B(?=(\d{3})+(?!\d))/g, ',')
}

function handleDelete(row) {
  ElMessageBox.confirm('确认删除该笔流水？', '确认删除', {
    confirmButtonText: '删除',
    cancelButtonText: '取消',
    type: 'warning',
    confirmButtonClass: 'el-button--danger',
  })
    .then(async () => {
      await deleteTransaction(row.id)
      ElMessage.success('已删除')
      fetchList()
    })
    .catch(() => {})
}

onMounted(async () => {
  const res = await getAccountList()
  accounts.value = res?.data?.list ?? res?.data ?? []
  if (!Array.isArray(accounts.value)) accounts.value = []
  fetchList()
})
</script>

<style scoped>
.success { color: var(--success-color); }
.danger { color: var(--danger-color); }
</style>
