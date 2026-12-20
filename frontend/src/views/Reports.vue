<template>
  <div class="page-container">
    <div class="page-header">
      <h2>报表</h2>
      <div class="actions">
        <el-button type="primary" :icon="Download" @click="exportExcel">导出 Excel</el-button>
        <el-button :icon="Document" @click="exportPdf">导出 PDF</el-button>
      </div>
    </div>
    <div class="search-bar">
      <el-form :model="query" inline>
        <el-form-item label="年份">
          <el-input-number v-model="query.year" :min="2020" :max="2100" style="width: 120px" />
        </el-form-item>
        <el-form-item label="月份">
          <el-select v-model="query.month" placeholder="全部" clearable style="width: 100px">
            <el-option v-for="m in 12" :key="m" :label="`${m}月`" :value="m" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="fetchData">查询</el-button>
        </el-form-item>
      </el-form>
    </div>
    <el-row :gutter="20">
      <el-col :span="12">
        <el-card class="section-card">
          <template #header><span class="section-title">月度汇总</span></template>
          <div v-if="monthly">
            <p>收入：<span class="success">{{ formatMoney(monthly.income) }}</span> 元</p>
            <p>支出：<span class="danger">{{ formatMoney(monthly.expense) }}</span> 元</p>
            <p>结余：{{ formatMoney(monthly.surplus) }} 元</p>
          </div>
          <el-empty v-else description="选择年月后查询" />
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card class="section-card">
          <template #header><span class="section-title">年度汇总</span></template>
          <div v-if="yearly">
            <p>收入：<span class="success">{{ formatMoney(yearly.income) }}</span> 元</p>
            <p>支出：<span class="danger">{{ formatMoney(yearly.expense) }}</span> 元</p>
            <p>结余：{{ formatMoney(yearly.surplus) }} 元</p>
          </div>
          <el-empty v-else description="选择年份后查询" />
        </el-card>
      </el-col>
    </el-row>
    <el-card class="section-card" style="margin-top: 20px">
      <template #header><span class="section-title">分类占比（支出）</span></template>
      <el-table :data="categoryBreakdown" border stripe>
        <el-table-column prop="name" label="分类" min-width="120">
          <template #default="{ row }">{{ row.name || `分类 #${row.category_id}` }}</template>
        </el-table-column>
        <el-table-column prop="total" label="金额（元）" width="120" align="right">
          <template #default="{ row }">{{ formatMoney(row.total) }}</template>
        </el-table-column>
        <el-table-column label="占比" width="100" align="right">
          <template #default="{ row }">{{ row.pct ?? row.percent }}%</template>
        </el-table-column>
      </el-table>
      <el-empty v-if="categoryBreakdown.length === 0 && !loading" description="暂无数据" />
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { getMonthlySummary, getYearlySummary, getCategoryBreakdown, getExportExcelUrl, getExportPdfUrl } from '@/api/reports'
import { ElMessage } from 'element-plus'
import { Download, Document } from '@element-plus/icons-vue'

const loading = ref(false)
const monthly = ref(null)
const yearly = ref(null)
const categoryBreakdown = ref([])
const query = reactive({
  year: new Date().getFullYear(),
  month: new Date().getMonth() + 1,
})

async function fetchData() {
  loading.value = true
  try {
    const [mRes, yRes, cRes] = await Promise.all([
      getMonthlySummary({ year: query.year, month: query.month }),
      getYearlySummary({ year: query.year }),
      getCategoryBreakdown({ year: query.year, month: query.month, kind: 'expense' }),
    ])
    monthly.value = mRes?.data ?? null
    yearly.value = yRes?.data ?? null
    const list = cRes?.data?.list ?? cRes?.data ?? []
    categoryBreakdown.value = Array.isArray(list) ? list : []
  } finally {
    loading.value = false
  }
}

function formatMoney(v) {
  const n = Number(v)
  if (Number.isNaN(n)) return '0.00'
  return n.toFixed(2).replace(/\B(?=(\d{3})+(?!\d))/g, ',')
}

function exportExcel() {
  const url = getExportExcelUrl({ year: query.year, month: query.month })
  window.open(url, '_blank')
  ElMessage.success('已发起导出')
}

function exportPdf() {
  const url = getExportPdfUrl({ year: query.year, month: query.month })
  window.open(url, '_blank')
  ElMessage.success('已发起导出')
}

onMounted(() => fetchData())
</script>

<style scoped>
.section-title { font-weight: bold; text-transform: uppercase; letter-spacing: 1px; }
.success { color: var(--success-color); }
.danger { color: var(--danger-color); }
</style>
