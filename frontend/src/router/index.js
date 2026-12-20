import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/stores/user'

const routes = [
  { path: '/login', name: 'Login', component: () => import('@/views/Login.vue'), meta: { title: '登录', requiresAuth: false } },
  { path: '/register', name: 'Register', component: () => import('@/views/Register.vue'), meta: { title: '注册', requiresAuth: false } },
  {
    path: '/',
    component: () => import('@/layouts/MainLayout.vue'),
    redirect: '/dashboard',
    meta: { requiresAuth: true },
    children: [
      { path: 'dashboard', name: 'Dashboard', component: () => import('@/views/Dashboard.vue'), meta: { title: '仪表盘' } },
      { path: 'accounts', name: 'Accounts', component: () => import('@/views/Accounts.vue'), meta: { title: '账户' } },
      { path: 'accounts/transfer', name: 'Transfer', component: () => import('@/views/Transfer.vue'), meta: { title: '转账' } },
      { path: 'categories', name: 'Categories', component: () => import('@/views/Categories.vue'), meta: { title: '分类' } },
      { path: 'transactions', name: 'Transactions', component: () => import('@/views/Transactions.vue'), meta: { title: '流水' } },
      { path: 'transactions/add', name: 'TransactionAdd', component: () => import('@/views/TransactionForm.vue'), meta: { title: '记一笔' } },
      { path: 'budgets', name: 'Budgets', component: () => import('@/views/Budgets.vue'), meta: { title: '预算' } },
      { path: 'reports', name: 'Reports', component: () => import('@/views/Reports.vue'), meta: { title: '报表' } },
      { path: 'invoices', name: 'Invoices', component: () => import('@/views/Invoices.vue'), meta: { title: '发票' } },
      { path: 'notifications', name: 'Notifications', component: () => import('@/views/Notifications.vue'), meta: { title: '通知' } },
      { path: 'profile', name: 'Profile', component: () => import('@/views/Profile.vue'), meta: { title: '个人资料' } },
      { path: 'system/users', name: 'SystemUsers', component: () => import('@/views/SystemUsers.vue'), meta: { title: '用户管理', roles: ['admin'] } },
    ],
  },
]

const router = createRouter({ history: createWebHistory(), routes })

router.beforeEach(async (to, from, next) => {
  document.title = to.meta.title ? `${to.meta.title} - 财务管理系统` : '财务管理系统'
  if (to.meta.requiresAuth === false) {
    next()
    return
  }
  const userStore = useUserStore()
  if (!userStore.inited) await userStore.fetchUser()
  if (!userStore.isAuthenticated) {
    next({ path: '/login', query: { redirect: to.fullPath } })
    return
  }
  if (to.meta.roles && to.meta.roles.length && !to.meta.roles.includes(userStore.role)) {
    next({ path: '/dashboard' })
    return
  }
  next()
})

export default router
