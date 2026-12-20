<template>
  <div class="dashboard-page page-container">
    <el-card v-loading="loading" class="dashboard-card">
      <template #header>
        <div class="card-header">
          <span class="section-title">仪表盘</span>
          <el-button :icon="Refresh" circle @click="fetchData" />
        </div>
      </template>
      <div v-if="!hasAnyData" class="empty-state">
        <el-empty description="暂无数据，去添加第一个账户或记第一笔流水吧">
          <el-button type="primary" @click="$router.push('/accounts')">添加账户</el-button>
          <el-button style="margin-left: 8px" @click="$router.push('/transactions/add')">记一笔</el-button>
        </el-empty>
      </div>
      <template v-else>
        <el-row :gutter="20" class="kpi-row">
          <el-col :xs="24" :sm="12" :md="6">
            <el-card class="kpi-card" shadow="hover">
              <div class="kpi-value">{{ totalAssets }}</div>
              <div class="kpi-label">总资产（元）</div>
            </el-card>
          </el-col>
          <el-col :xs="24" :sm="12" :md="6">
            <el-card class="kpi-card" shadow="hover">
              <div class="kpi-value success">{{ monthIncome }}</div>
              <div class="kpi-label">本月收入（元）</div>
            </el-card>
          </el-col>
          <el-col :xs="24" :sm="12" :md="6">
            <el-card class="kpi-card" shadow="hover">
              <div class="kpi-value danger">{{ monthExpense }}</div>
              <div class="kpi-label">本月支出（元）</div>
            </el-card>
          </el-col>
          <el-col :xs="24" :sm="12" :md="6">
            <el-card class="kpi-card" shadow="hover">
              <div class="kpi-value">{{ monthBalance }}</div>
              <div class="kpi-label">本月结余（元）</div>
            </el-card>
          </el-col>
        </el-row>
        <el-row :gutter="20" style="margin-top: 20px">
          <el-col :span="24">
            <el-card class="section-card">
              <template #header>
                <span class="section-title">最近流水</span>
                <el-button type="primary" link @click="$router.push('/transactions')">查看全部</el-button>
              </template>
              <el-table :data="recentList" border stripe>
                <el-table-column prop="date" label="日期" width="110" />
                <el-table-column prop="type_display" label="类型" width="80">
                  <template #default="{ row }">
                    <el-tag :type="row.type === 'income' ? 'success' : 'danger'" size="small">
                      {{ row.type === 'income' ? '收入' : '支出' }}
                    </el-tag>
                  </template>
                </el-table-column>
                <el-table-column prop="amount" label="金额" width="120" align="right">
                  <template #default="{ row }">
                    <span :class="row.type === 'income' ? 'success' : 'danger'">
                      {{ row.type === 'income' ? '+' : '-' }}{{ formatMoney(row.amount) }}
                    </span>
                  </template>
                </el-table-column>
                <el-table-column prop="category_name" label="分类" min-width="100" />
                <el-table-column prop="remark" label="备注" min-width="120" show-overflow-tooltip />
              </el-table>
              <el-empty v-if="recentList.length === 0 && !loading" description="暂无流水" />
            </el-card>
          </el-col>
        </el-row>
      </template>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { getDashboard } from '@/api/reports'
import { getTransactionList } from '@/api/transactions'
import { Refresh } from '@element-plus/icons-vue'

const loading = ref(true)
const dashboard = ref(null)

const totalAssets = computed(() => formatMoney(dashboard.value?.total_balance ?? 0))
const monthIncome = computed(() => formatMoney(dashboard.value?.month_income ?? 0))
const monthExpense = computed(() => formatMoney(dashboard.value?.month_expense ?? 0))
const monthBalance = computed(() => formatMoney(dashboard.value?.month_surplus ?? 0))
const recentList = ref([])
const hasAnyData = computed(() => {
  const d = dashboard.value
  const hasBalance = Number(d?.total_balance ?? 0) !== 0
  const hasIncome = Number(d?.month_income ?? 0) !== 0
  const hasExpense = Number(d?.month_expense ?? 0) !== 0
  return hasBalance || hasIncome || hasExpense || recentList.value.length > 0
})

function formatMoney(v) {
  const n = Number(v)
  if (Number.isNaN(n)) return '0.00'
  return n.toFixed(2).replace(/\B(?=(\d{3})+(?!\d))/g, ',')
}

async function fetchData() {
  loading.value = true
  try {
    const [res, txRes] = await Promise.all([
      getDashboard(),
      getTransactionList({ page_size: 10, page: 1 }).catch(() => null),
    ])
    if (res && res.data) dashboard.value = res.data
    else dashboard.value = null
    const list = txRes?.data?.list ?? txRes?.data ?? []
    recentList.value = Array.isArray(list) ? list.map((t) => ({
      ...t,
      date: t.transaction_date || t.date || '-',
      category_name: t.category_name || t.category || '-',
      type_display: t.transaction_type === 'income' || t.type === 'income' ? '收入' : '支出',
      type: t.transaction_type || t.type || 'expense',
      amount: t.amount,
    })) : []
  } finally {
    loading.value = false
  }
}

onMounted(() => fetchData())
</script>

<style lang="scss" scoped>
.dashboard-page { padding: 20px; }
.dashboard-card :deep(.el-card__header) {
  background: var(--bg-secondary);
  border-bottom: 1px solid var(--border-color);
  color: var(--text-color);
}
.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.section-title {
  font-weight: bold;
  text-transform: uppercase;
  letter-spacing: 2px;
  color: var(--text-color);
}
.kpi-row { margin-bottom: 0; }
.kpi-card {
  background: var(--card-bg);
  border: 1px solid var(--card-border);
  margin-bottom: 16px;
}
.kpi-card:hover {
  border-color: var(--primary-color);
  box-shadow: 0 0 15px var(--card-shadow);
  transform: translateY(-2px);
}
.kpi-value {
  font-size: 28px;
  font-weight: 800;
  color: var(--primary-color);
}
.kpi-value.success { color: var(--success-color); }
.kpi-value.danger { color: var(--danger-color); }
.kpi-label {
  font-size: 13px;
  color: var(--text-secondary);
  text-transform: uppercase;
  margin-top: 4px;
}
.section-card {
  background: var(--card-bg);
  border: 1px solid var(--card-border);
}
.section-card :deep(.el-card__header) {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: var(--bg-secondary);
  border-bottom: 1px solid var(--border-color);
  color: var(--text-color);
}
</style>
