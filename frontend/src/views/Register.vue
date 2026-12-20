<template>
  <div class="register-page">
    <div class="overlay-mask"></div>
    <div class="theme-switcher-login">
      <el-dropdown trigger="click" @command="onTheme">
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
    </div>
    <div class="register-container">
      <div class="left-panel">
        <div class="left-content">
          <div class="logo-section">
            <h1 class="glow-text">FMS</h1>
            <p class="subtitle">财务管理系统</p>
          </div>
          <ul class="features-section">
            <li>账户与流水统一管理</li>
            <li>预算与报表一目了然</li>
            <li>多角色权限与审计</li>
          </ul>
        </div>
      </div>
      <div class="right-panel">
        <div class="register-form-wrapper">
          <div class="form-header">
            <h2>注册</h2>
            <p class="form-subtitle">创建您的账号</p>
          </div>
          <el-form
            ref="formRef"
            :model="form"
            :rules="rules"
            label-position="top"
            class="register-form"
            @submit.prevent="handleSubmit"
          >
            <el-form-item label="邮箱" prop="email">
              <el-input v-model="form.email" placeholder="请输入邮箱" size="large" :prefix-icon="Message" clearable />
            </el-form-item>
            <el-form-item label="昵称" prop="nickname">
              <el-input v-model="form.nickname" placeholder="选填" size="large" :prefix-icon="User" clearable />
            </el-form-item>
            <el-form-item label="密码" prop="password">
              <el-input
                v-model="form.password"
                type="password"
                placeholder="至少6位"
                size="large"
                :prefix-icon="Lock"
                show-password
              />
            </el-form-item>
            <el-form-item label="确认密码" prop="password2">
              <el-input
                v-model="form.password2"
                type="password"
                placeholder="再次输入密码"
                size="large"
                :prefix-icon="Lock"
                show-password
                @keyup.enter="handleSubmit"
              />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" size="large" :loading="loading" class="submit-btn" @click="handleSubmit">
                注册
              </el-button>
            </el-form-item>
          </el-form>
          <p class="footer-link">
            已有账号？
            <router-link to="/login">立即登录</router-link>
          </p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useThemeStore } from '@/stores/theme'
import { useUserStore } from '@/stores/user'
import { register } from '@/api/auth'
import { ElMessage } from 'element-plus'
import { Message, Lock, User, Brush, ArrowDown } from '@element-plus/icons-vue'

const router = useRouter()
const themeStore = useThemeStore()
const userStore = useUserStore()

const formRef = ref(null)
const loading = ref(false)
const form = reactive({ email: '', nickname: '', password: '', password2: '' })

const validatePass2 = (rule, value, callback) => {
  if (value !== form.password) callback(new Error('两次密码不一致'))
  else callback()
}
const rules = {
  email: [{ required: true, message: '请输入邮箱', trigger: 'blur' }, { type: 'email', message: '请输入有效邮箱', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }, { min: 6, message: '密码至少6位', trigger: 'blur' }],
  password2: [{ required: true, message: '请确认密码', trigger: 'blur' }, { validator: validatePass2, trigger: 'blur' }],
}

onMounted(() => themeStore.initTheme())

function onTheme(name) {
  themeStore.setTheme(name)
  ElMessage.success(`已切换为 ${themeStore.themes.find((t) => t.name === name)?.label || name} 主题`)
}

async function handleSubmit() {
  await formRef.value?.validate().catch(() => {})
  loading.value = true
  try {
    await register(form)
    ElMessage.success('注册成功，请登录')
    router.push('/login')
  } finally {
    loading.value = false
  }
}
</script>

<style lang="scss" scoped>
.register-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
  position: relative;
  background: #000;
}
.register-page::before {
  content: '';
  position: absolute;
  inset: 0;
  background: radial-gradient(circle at 20% 50%, rgba(0, 255, 0, 0.08) 0%, transparent 50%);
  pointer-events: none;
}
.overlay-mask {
  position: absolute;
  inset: 0;
  background: radial-gradient(ellipse at center, rgba(0, 0, 0, 0.7) 0%, rgba(0, 0, 0, 0.9) 100%);
  z-index: 1;
}
.theme-switcher-login {
  position: fixed;
  top: 30px;
  right: 30px;
  z-index: 100;
}
.theme-btn {
  color: var(--primary-color);
  border-color: var(--primary-color);
}
.register-container {
  position: relative;
  z-index: 10;
  max-width: 1000px;
  width: 100%;
  display: grid;
  grid-template-columns: 1fr 1fr;
  background: rgba(20, 20, 20, 0.95);
  border-radius: 20px;
  border: 2px solid var(--primary-color);
  box-shadow: 0 0 30px var(--shadow-color);
  backdrop-filter: blur(10px);
  min-height: 560px;
}
.left-panel {
  background: linear-gradient(135deg, rgba(0, 255, 0, 0.1) 0%, transparent 60%);
  border-right: 1px solid rgba(0, 255, 0, 0.3);
  border-radius: 20px 0 0 20px;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 40px;
}
.left-content .logo-section h1 {
  font-size: 2.5rem;
  letter-spacing: 4px;
  margin-bottom: 8px;
}
.subtitle { color: var(--primary-color); opacity: 0.8; font-size: 1rem; }
.features-section {
  list-style: none;
  margin-top: 24px;
  color: var(--text-secondary);
}
.features-section li { margin-bottom: 12px; }
.right-panel {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 40px;
}
.register-form-wrapper { max-width: 420px; width: 100%; }
.form-header { text-align: center; margin-bottom: 24px; }
.form-header h2 { font-size: 1.5rem; color: var(--text-color); margin-bottom: 8px; }
.form-subtitle { font-size: 13px; color: var(--text-secondary); }
.register-form :deep(.el-form-item) { margin-bottom: 16px; }
.register-form :deep(.el-input__wrapper) {
  border-radius: 10px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid var(--border-color);
}
.register-form :deep(.el-input__wrapper:hover),
.register-form :deep(.el-input__wrapper.is-focus) {
  border-color: var(--primary-color);
  box-shadow: 0 0 0 1px var(--primary-color);
}
.submit-btn { width: 100%; height: 44px; border-radius: 10px; }
.footer-link { text-align: center; color: var(--text-secondary); font-size: 14px; margin-top: 16px; }
.footer-link a { color: var(--primary-color); margin-left: 4px; }
@media (max-width: 768px) {
  .register-container { grid-template-columns: 1fr; }
  .left-panel { display: none; }
}
</style>
