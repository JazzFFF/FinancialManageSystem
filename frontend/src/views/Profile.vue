<template>
  <div class="page-container">
    <div class="page-header">
      <h2>个人资料</h2>
    </div>
    <el-card class="form-card">
      <el-tabs>
        <el-tab-pane label="资料" name="profile">
          <el-form ref="profileFormRef" :model="profileForm" label-position="top" style="max-width: 480px">
            <el-form-item label="邮箱">
              <el-input v-model="profileForm.email" disabled />
            </el-form-item>
            <el-form-item label="昵称">
              <el-input v-model="profileForm.nickname" placeholder="选填" maxlength="64" show-word-limit />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" :loading="profileLoading" @click="saveProfile">保存</el-button>
            </el-form-item>
          </el-form>
        </el-tab-pane>
        <el-tab-pane label="修改密码" name="password">
          <el-form ref="pwdFormRef" :model="pwdForm" :rules="pwdRules" label-position="top" style="max-width: 480px">
            <el-form-item label="当前密码" prop="old_password">
              <el-input v-model="pwdForm.old_password" type="password" placeholder="当前密码" show-password />
            </el-form-item>
            <el-form-item label="新密码" prop="new_password">
              <el-input v-model="pwdForm.new_password" type="password" placeholder="至少6位" show-password />
            </el-form-item>
            <el-form-item label="确认新密码" prop="new_password2">
              <el-input v-model="pwdForm.new_password2" type="password" placeholder="再次输入" show-password />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" :loading="pwdLoading" @click="changePassword">修改密码</el-button>
            </el-form-item>
          </el-form>
        </el-tab-pane>
      </el-tabs>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useUserStore } from '@/stores/user'
import { getMe, updateProfile, changePassword as apiChangePassword } from '@/api/auth'
import { ElMessage } from 'element-plus'

const userStore = useUserStore()
const profileFormRef = ref(null)
const pwdFormRef = ref(null)
const profileLoading = ref(false)
const pwdLoading = ref(false)
const profileForm = reactive({ email: '', nickname: '' })
const pwdForm = reactive({ old_password: '', new_password: '', new_password2: '' })
const pwdRules = {
  old_password: [{ required: true, message: '请输入当前密码', trigger: 'blur' }],
  new_password: [{ required: true, message: '请输入新密码', trigger: 'blur' }, { min: 6, message: '至少6位', trigger: 'blur' }],
  new_password2: [
    { required: true, message: '请再次输入新密码', trigger: 'blur' },
    { validator: (r, v, cb) => (v !== pwdForm.new_password ? cb(new Error('两次输入不一致')) : cb()), trigger: 'blur' },
  ],
}

onMounted(async () => {
  const res = await getMe()
  if (res?.data) {
    profileForm.email = res.data.email ?? ''
    profileForm.nickname = res.data.nickname ?? ''
  }
})

async function saveProfile() {
  profileLoading.value = true
  try {
    await updateProfile({ nickname: profileForm.nickname })
    userStore.nickname = profileForm.nickname
    ElMessage.success('保存成功')
  } finally {
    profileLoading.value = false
  }
}

async function changePassword() {
  await pwdFormRef.value?.validate().catch(() => {})
  pwdLoading.value = true
  try {
    await apiChangePassword({
      old_password: pwdForm.old_password,
      new_password: pwdForm.new_password,
    })
    ElMessage.success('密码已修改')
    pwdForm.old_password = ''
    pwdForm.new_password = ''
    pwdForm.new_password2 = ''
  } finally {
    pwdLoading.value = false
  }
}
</script>

<style scoped>
.form-card { max-width: 560px; }
</style>
