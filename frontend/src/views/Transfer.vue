<template>
  <div class="page-container">
    <div class="page-header">
      <h2>转账</h2>
      <el-button @click="$router.push('/accounts')">返回账户</el-button>
    </div>
    <el-card class="form-card">
      <el-form ref="formRef" :model="form" :rules="rules" label-position="top" style="max-width: 480px">
        <el-form-item label="转出账户" prop="from_account_id">
          <el-select v-model="form.from_account_id" placeholder="请选择" filterable style="width: 100%">
            <el-option v-for="a in accounts" :key="a.id" :label="a.name" :value="a.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="转入账户" prop="to_account_id">
          <el-select v-model="form.to_account_id" placeholder="请选择" filterable style="width: 100%">
            <el-option v-for="a in accounts" :key="a.id" :label="a.name" :value="a.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="金额（元）" prop="amount">
          <el-input-number v-model="form.amount" :min="0.01" :precision="2" style="width: 100%" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="form.remark" type="textarea" :rows="2" placeholder="选填" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="loading" @click="submit">确认转账</el-button>
          <el-button @click="$router.push('/accounts')">取消</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getAccountList, transfer as apiTransfer } from '@/api/accounts'
import { ElMessage, ElMessageBox } from 'element-plus'

const router = useRouter()
const formRef = ref(null)
const loading = ref(false)
const accounts = ref([])
const form = reactive({
  from_account_id: null,
  to_account_id: null,
  amount: null,
  remark: '',
})
const rules = {
  from_account_id: [{ required: true, message: '请选择转出账户', trigger: 'change' }],
  to_account_id: [
    { required: true, message: '请选择转入账户', trigger: 'change' },
    {
      validator: (rule, value, cb) => {
        if (value && value === form.from_account_id) cb(new Error('转出与转入不能为同一账户'))
        else cb()
      },
      trigger: 'change',
    },
  ],
  amount: [{ required: true, message: '请输入金额', trigger: 'blur' }],
}

onMounted(async () => {
  const res = await getAccountList()
  const data = res?.data?.list ?? res?.data ?? []
  accounts.value = Array.isArray(data) ? data.filter((a) => a.is_active !== false) : []
})

async function submit() {
  await formRef.value?.validate().catch(() => {})
  await ElMessageBox.confirm('确认执行该笔转账？', '确认', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'info',
  }).catch(() => {})
  loading.value = true
  try {
    await apiTransfer({
      from_account_id: form.from_account_id,
      to_account_id: form.to_account_id,
      amount: form.amount,
      remark: form.remark || undefined,
    })
    ElMessage.success('转账成功')
    router.push('/accounts')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.form-card { max-width: 560px; }
</style>
