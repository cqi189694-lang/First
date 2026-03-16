<template>
  <div class="login-page">
    <el-card class="login-card">
      <template #header>
        <span>登录</span>
      </template>

      <el-form :model="form" label-width="80px">
        <el-form-item label="用户名">
          <el-input v-model="form.username" placeholder="请输入用户名" />
        </el-form-item>
        <el-form-item label="密码">
          <el-input
            v-model="form.password"
            type="password"
            show-password
            placeholder="请输入密码"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="loading" @click="handleLogin">
            登录
          </el-button>
          <el-button type="text" @click="goRegister">没有账号？去注册</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { login } from '@/api/auth'

const router = useRouter()
const loading = ref(false)
const form = ref({
  username: '',
  password: ''
})

const handleLogin = async () => {
  if (!form.value.username || !form.value.password) {
    ElMessage.warning('请输入用户名和密码')
    return
  }
  loading.value = true
  try {
    const res = await login({
      username: form.value.username,
      password: form.value.password
    })
    if (res?.access_token) {
      localStorage.setItem('token', res.access_token)
      localStorage.setItem('userId', res.user_id)
      localStorage.setItem('username', res.username)
      ElMessage.success('登录成功')
      router.push('/analysis')
    }
  } catch (error) {
    console.error('登录失败:', error)
  } finally {
    loading.value = false
  }
}

const goRegister = () => {
  router.push('/register')
}
</script>

<style>
/* 全局禁止滚动 */
html, body {
  height: 100%;
  overflow: hidden;
  margin: 0;
  padding: 0;
}
</style>

<style scoped>
.login-page {
  height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
}

.login-card {
  width: 600px;
  padding: 40px;
  
  :deep(.el-card__header) {
    text-align: center;
    font-size: 28px;
    font-weight: bold;
    padding: 20px;
  }
  
  :deep(.el-form-item__label) {
    font-size: 16px;
  }
  
  :deep(.el-input__inner) {
    height: 44px;
    font-size: 16px;
  }
  
  :deep(.el-button) {
    height: 44px;
    font-size: 16px;
    padding: 0 30px;
  }
}
</style>
