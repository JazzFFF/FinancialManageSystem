<template>
  <div class="page-container">
    <div class="page-header">
      <h2>发票</h2>
      <div class="actions">
        <el-button type="primary" :icon="Upload" :loading="uploading" @click="triggerUpload">上传发票</el-button>
        <input ref="fileInputRef" type="file" accept=".pdf,.jpg,.jpeg,.png" style="display: none" @change="onFileSelect" />
      </div>
    </div>
    <el-card v-loading="loading">
      <el-table :data="list" border stripe>
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column label="文件" min-width="160">
          <template #default="{ row }">
            <a v-if="row.file_url" :href="row.file_url" target="_blank" rel="noopener">查看</a>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column prop="transaction_id" label="关联流水" width="100">
          <template #default="{ row }">
            <el-button v-if="row.transaction_id" link type="primary" size="small" @click="$router.push(`/transactions?highlight=${row.transaction_id}`)">{{ row.transaction_id }}</el-button>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="上传时间" width="180" />
        <el-table-column label="操作" width="140" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" size="small" @click="openLinkDialog(row)">关联流水</el-button>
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
        <el-empty description="暂无发票，可上传 PDF 或图片" />
      </div>
    </el-card>
    <el-dialog v-model="linkDialogVisible" title="关联流水" width="400" destroy-on-close>
      <el-form v-if="currentInvoice" label-position="top">
        <el-form-item label="流水 ID">
          <el-input-number v-model="linkTransactionId" :min="1" placeholder="输入流水 ID" style="width: 100%" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="linkDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="linkLoading" @click="submitLink">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import request from '@/api/request'
import { getInvoiceList, updateInvoice } from '@/api/invoices'
import { ElMessage } from 'element-plus'
import { Upload } from '@element-plus/icons-vue'

const loading = ref(false)
const list = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(20)
const linkDialogVisible = ref(false)
const currentInvoice = ref(null)
const linkTransactionId = ref(null)
const linkLoading = ref(false)
const uploading = ref(false)
const fileInputRef = ref(null)

function triggerUpload() {
  fileInputRef.value?.click()
}

function beforeUpload(file) {
  const ok = ['application/pdf', 'image/jpeg', 'image/png', 'image/jpg'].includes(file.type)
  if (!ok) {
    ElMessage.error('仅支持 PDF、JPG、PNG')
    return false
  }
  if (file.size > 5 * 1024 * 1024) {
    ElMessage.error('文件不超过 5MB')
    return false
  }
  return true
}

async function onFileSelect(e) {
  const file = e.target.files?.[0]
  if (!file) return
  if (!beforeUpload(file)) {
    e.target.value = ''
    return
  }
  uploading.value = true
  const form = new FormData()
  form.append('file', file)
  try {
    await request({ url: '/invoices/', method: 'post', data: form })
    ElMessage.success('上传成功')
    fetchList()
  } catch {
    ElMessage.error('上传失败')
  } finally {
    uploading.value = false
    e.target.value = ''
  }
}

async function fetchList() {
  loading.value = true
  try {
    const res = await getInvoiceList({ page: page.value, page_size: pageSize.value })
    list.value = res?.data?.list ?? res?.data ?? []
    if (!Array.isArray(list.value)) list.value = []
    total.value = res?.data?.total ?? list.value.length
  } finally {
    loading.value = false
  }
}

function openLinkDialog(row) {
  currentInvoice.value = row
  linkTransactionId.value = row.transaction_id || null
  linkDialogVisible.value = true
}

async function submitLink() {
  if (!currentInvoice.value) return
  linkLoading.value = true
  try {
    await updateInvoice(currentInvoice.value.id, { transaction_id: linkTransactionId.value || null })
    ElMessage.success('已关联')
    linkDialogVisible.value = false
    fetchList()
  } finally {
    linkLoading.value = false
  }
}

onMounted(() => fetchList())
</script>
