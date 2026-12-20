<template>
  <div class="page-container">
    <div class="page-header">
      <h2>通知</h2>
    </div>
    <el-card v-loading="loading">
      <el-table :data="list" border stripe>
        <el-table-column prop="title" label="标题" min-width="160" />
        <el-table-column prop="content" label="内容" min-width="200" show-overflow-tooltip />
        <el-table-column prop="is_read" label="状态" width="90">
          <template #default="{ row }">
            <el-tag :type="row.is_read ? 'info' : 'warning'" size="small">
              {{ row.is_read ? '已读' : '未读' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="时间" width="180" />
        <el-table-column label="操作" width="100" fixed="right">
          <template #default="{ row }">
            <el-button v-if="!row.is_read" link type="primary" size="small" @click="markRead(row)">标为已读</el-button>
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
        <el-empty description="暂无通知" />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getNotificationList, markNotificationRead } from '@/api/notifications'
import { ElMessage } from 'element-plus'

const loading = ref(false)
const list = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(20)

async function fetchList() {
  loading.value = true
  try {
  const res = await getNotificationList({ page: page.value, page_size: pageSize.value })
  list.value = res?.data?.list ?? res?.data ?? []
  if (!Array.isArray(list.value)) list.value = []
  total.value = res?.data?.total ?? list.value.length
  } finally {
    loading.value = false
  }
}

async function markRead(row) {
  try {
    await markNotificationRead(row.id)
    row.is_read = true
    ElMessage.success('已标为已读')
  } catch {
    ElMessage.error('操作失败')
  }
}

onMounted(() => fetchList())
</script>
