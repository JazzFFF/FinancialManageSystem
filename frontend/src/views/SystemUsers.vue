<template>
  <div class="page-container">
    <div class="page-header">
      <h2>用户管理</h2>
      <span class="muted">仅管理员可见</span>
    </div>
    <el-card v-loading="loading">
      <el-table :data="list" border stripe>
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="email" label="邮箱" min-width="180" />
        <el-table-column prop="nickname" label="昵称" width="120" />
        <el-table-column prop="role" label="角色" width="100">
          <template #default="{ row }">
            <el-tag :type="row.role === 'admin' ? 'danger' : (row.role === 'finance' ? 'warning' : 'info')" size="small">
              {{ row.role === 'admin' ? '管理员' : (row.role === 'finance' ? '财务' : '只读') }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="is_active" label="状态" width="90">
          <template #default="{ row }">
            <el-tag :type="row.is_active ? 'success' : 'info'" size="small">
              {{ row.is_active ? '正常' : '停用' }}
            </el-tag>
          </template>
        </el-table-column>
      </el-table>
      <div v-if="list.length === 0 && !loading" class="empty-state">
        <el-empty description="暂无用户数据" />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getUserList } from '@/api/auth'
import { useUserStore } from '@/stores/user'

const userStore = useUserStore()
const loading = ref(false)
const list = ref([])

async function fetchList() {
  if (!userStore.isAdmin) return
  loading.value = true
  try {
    const res = await getUserList()
    list.value = res?.data?.list ?? res?.data ?? []
    if (!Array.isArray(list.value)) list.value = []
  } finally {
    loading.value = false
  }
}

onMounted(() => fetchList())
</script>

<style scoped>
.muted { color: var(--text-muted); font-size: 12px; margin-left: 12px; }
</style>
