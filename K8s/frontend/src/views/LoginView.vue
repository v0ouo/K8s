<template>
  <div class="login-container">
    <el-card class="login-card" shadow="always">
      <h2 style="text-align: center; margin-bottom: 20px;">任務管理系統</h2>
      
      <el-form :model="form" @keyup.enter="handleLogin">
        <el-form-item>
          <el-input v-model="form.username" placeholder="請輸入帳號" prefix-icon="User" size="large" />
        </el-form-item>
        <el-form-item>
          <el-input v-model="form.password" type="password" placeholder="請輸入密碼" prefix-icon="Lock" size="large" show-password />
        </el-form-item>
        
        <el-button type="primary" size="large" style="width: 100%; margin-bottom: 10px;" @click="handleLogin" :loading="loading">
          登入
        </el-button>
        <el-button size="large" style="width: 100%; margin-left: 0;" @click="handleRegister" :loading="loading">
          註冊新帳號
        </el-button>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { ElMessage } from 'element-plus'
import api from '@/api/index'

const router = useRouter()
const userStore = useUserStore()
const loading = ref(false)

const form = reactive({
  username: '',
  password: ''
})

const handleLogin = async () => {
  if (!form.username || !form.password) return ElMessage.warning('請輸入帳號與密碼')
  loading.value = true
  try {
    const res = await api.post('/users/login', form)
    userStore.login(res.data.token, res.data.username)
    ElMessage.success('登入成功！')
    router.push('/board')
  } catch (error) {
    ElMessage.error(error.response?.data?.error || '登入失敗')
  } finally {
    loading.value = false
  }
}

const handleRegister = async () => {
  if (!form.username || !form.password) return ElMessage.warning('請輸入帳號與密碼')
  loading.value = true
  try {
    await api.post('/users/register', form)
    ElMessage.success('註冊成功！請直接點擊登入')
  } catch (error) {
    ElMessage.error(error.response?.data?.error || '註冊失敗')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-container {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 100vh;
}
.login-card {
  width: 400px;
  border-radius: 12px;
}
</style>