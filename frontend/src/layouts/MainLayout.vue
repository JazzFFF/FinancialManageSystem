<template>
  <div class="main-layout">
    <div class="cyber-grid-bg" aria-hidden="true"></div>
    <el-container>
      <el-aside :width="themeStore.sidebarCollapsed ? '64px' : '220px'" class="main-aside">
        <div class="logo-section">
          <span v-if="!themeStore.sidebarCollapsed" class="logo-text glow-text">FMS</span>
          <el-icon v-else><Monitor /></el-icon>
        </div>
        <el-menu
          :default-active="$route.path"
          :collapse="themeStore.sidebarCollapsed"
          :collapse-transition="false"
          router
          class="main-menu"
        >
          <el-menu-item index="/dashboard">
            <el-icon><DataAnalysis /></el-icon>
            <template #title>仪表盘</template>
          </el-menu-item>
          <el-menu-item index="/accounts">
            <el-icon><Wallet /></el-icon>
            <template #title>账户</template>
          </el-menu-item>
          <el-menu-item index="/categories">
            <el-icon><Folder /></el-icon>
            <template #title>分类</template>
          </el-menu-item>
          <el-menu-item index="/transactions">
            <el-icon><List /></el-icon>
            <template #title>流水</template>
          </el-menu-item>
          <el-menu-item index="/budgets">
            <el-icon><PieChart /></el-icon>
            <template #title>预算</template>
          </el-menu-item>
          <el-menu-item index="/reports">
            <el-icon><TrendCharts /></el-icon>
            <template #title>报表</template>
          </el-menu-item>
          <el-menu-item index="/invoices">
            <el-icon><Document /></el-icon>
            <template #title>发票</template>
          </el-menu-item>
          <el-menu-item index="/notifications">
            <el-icon><Bell /></el-icon>
            <template #title>通知</template>
            <el-badge v-if="unreadCount > 0" :value="unreadCount" :max="99" class="menu-badge" />
          </el-menu-item>
          <el-menu-item index="/profile">
            <el-icon><User /></el-icon>
            <template #title>个人资料</template>
          </el-menu-item>
          <el-menu-item v-if="userStore.isAdmin" index="/system/users">
            <el-icon><Setting /></el-icon>
            <template #title>用户管理</template>
          </el-menu-item>
        </el-menu>
        <div class="sidebar-footer">
          <el-button text circle @click="themeStore.toggleSidebar()">
            <el-icon><Fold v-if="!themeStore.sidebarCollapsed" /><Expand v-else /></el-icon>
          </el-button>
        </div>
      </el-aside>
      <el-container direction="vertical">
        <el-header class="main-header">
          <span class="header-title">
            <span class="prompt">>_</span>
            <span class="title-text">{{ $route.meta.title || '仪表盘' }}</span>
          </span>
          <div class="header-right">
            <el-dropdown trigger="click" @command="onThemeChange">
              <el-button class="theme-btn">
                <el-icon><Brush /></el-icon>
                <span>主题</span>
                <el-icon class="el-icon--right"><ArrowDown /></el-icon>
              </el-button>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item
                    v-for="t in themeStore.themes"
                    :key="t.name"
                    :command="t.name"
                    :class="{ active: themeStore.currentTheme === t.name }"
                  >
                    {{ t.label }}
                  </el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
            <el-dropdown trigger="click" @command="onUserCommand">
              <span class="user-trigger">
                <el-avatar :size="32">{{ (userStore.nickname || userStore.email || 'U')[0].toUpperCase() }}</el-avatar>
                <span class="user-name">{{ userStore.nickname || userStore.email }}</span>
                <el-icon><ArrowDown /></el-icon>
              </span>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item command="profile">个人资料</el-dropdown-item>
                  <el-dropdown-item command="logout">退出登录</el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </div>
        </el-header>
        <el-main class="main-content">
          <transition name="page-fade" mode="out-in">
            <router-view />
          </transition>
        </el-main>
      </el-container>
    </el-container>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useThemeStore } from '@/stores/theme'
import { useUserStore } from '@/stores/user'
import { logout } from '@/api/auth'
import { getNotificationList } from '@/api/notifications'
import { ElMessage } from 'element-plus'
import {
  Monitor,
  DataAnalysis,
  Wallet,
  Folder,
  List,
  PieChart,
  TrendCharts,
  Document,
  Bell,
  User,
  Setting,
  Fold,
  Expand,
  Brush,
  ArrowDown,
} from '@element-plus/icons-vue'

const router = useRouter()
const themeStore = useThemeStore()
const userStore = useUserStore()

const unreadCount = ref(0)

onMounted(() => {
  getNotificationList({ page_size: 100 })
    .then((res) => {
      const list = res?.data?.list || res?.data
      if (Array.isArray(list)) unreadCount.value = list.filter((n) => !n.is_read).length
    })
    .catch(() => {})
})

function onThemeChange(name) {
  themeStore.setTheme(name)
  ElMessage.success(`已切换为 ${themeStore.themes.find((t) => t.name === name)?.label || name} 主题`)
}

function onUserCommand(cmd) {
  if (cmd === 'profile') router.push('/profile')
  if (cmd === 'logout') {
    logout()
      .then(() => {
        userStore.clearUser()
        router.push('/login')
        ElMessage.success('已退出登录')
      })
      .catch(() => {})
  }
}
</script>

<style lang="scss" scoped>
.main-layout {
  height: 100vh;
  position: relative;
  overflow: hidden;
}
.cyber-grid-bg {
  position: fixed;
  inset: 0;
  z-index: 0;
  pointer-events: none;
  background-image:
    linear-gradient(var(--border-color) 1px, transparent 1px),
    linear-gradient(90deg, var(--border-color) 1px, transparent 1px);
  background-size: 50px 50px;
  opacity: 0.05;
}
.main-aside {
  position: relative;
  z-index: 1;
  background: var(--sidebar-bg);
  border-right: 2px solid var(--border-color);
  box-shadow: 2px 0 10px rgba(0, 0, 0, 0.3);
  transition: width 0.3s ease;
  display: flex;
  flex-direction: column;
}
.logo-section {
  height: 64px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-bottom: 2px solid var(--primary-color);
  color: var(--text-color);
  font-weight: bold;
  font-size: 1.2rem;
}
.logo-text { font-family: 'Courier New', Monaco, Menlo, monospace; }
.main-menu {
  flex: 1;
  background: transparent !important;
  border: none !important;
  font-family: 'Courier New', Monaco, Menlo, monospace;
}
.main-menu .el-menu-item {
  border-left: 3px solid transparent;
  color: var(--text-color);
}
.main-menu .el-menu-item:hover {
  background: var(--sidebar-hover) !important;
  border-left-color: var(--primary-color);
  color: var(--primary-color);
}
.main-menu .el-menu-item.is-active {
  background: var(--sidebar-active) !important;
  border-left-color: var(--primary-color);
  color: var(--primary-color);
  font-weight: bold;
}
.menu-badge { margin-left: 4px; }
.sidebar-footer {
  border-top: 2px solid var(--border-color);
  padding: 10px;
  display: flex;
  justify-content: center;
}
.sidebar-footer .el-button {
  color: var(--primary-color);
  border-color: var(--primary-color);
}
.sidebar-footer .el-button:hover {
  background: var(--primary-color);
  color: #fff;
  transform: scale(1.05);
}
.main-header {
  height: 64px;
  background: var(--header-bg);
  border-bottom: 2px solid var(--header-border);
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.3);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
  position: relative;
  z-index: 1;
}
.header-title .prompt {
  color: var(--primary-color);
  margin-right: 8px;
  animation: blink 1s step-end infinite;
}
.title-text {
  color: var(--text-color);
  text-transform: uppercase;
  letter-spacing: 2px;
  font-size: 1rem;
}
.header-right { display: flex; align-items: center; gap: 16px; }
.theme-btn {
  color: var(--primary-color);
  border-color: var(--primary-color);
}
.theme-btn:hover {
  background: var(--primary-color);
  color: #fff;
  box-shadow: 0 0 10px var(--primary-color);
}
.user-trigger {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  color: var(--text-color);
}
.user-name { max-width: 120px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.main-content {
  padding: 20px;
  background: var(--bg-color);
  overflow-y: auto;
  height: calc(100vh - 64px);
  position: relative;
  z-index: 1;
}
</style>
