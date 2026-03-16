<template>
  <div class="register-page">
    <el-card class="register-card">
      <template #header>
        <span>注册</span>
      </template>

      <el-form :model="form" label-width="80px">
        <el-form-item label="用户名">
          <el-input v-model="form.username" placeholder="请输入用户名" />
        </el-form-item>
        <el-form-item label="邮箱">
          <el-input v-model="form.email" placeholder="请输入邮箱" />
        </el-form-item>
        <el-form-item label="验证码">
          <div class="code-row">
            <el-input v-model="form.code" placeholder="6位验证码" />
            <el-button
              :loading="sending"
              :disabled="countdown > 0"
              @click="handleSendCode"
            >
              {{ countdown > 0 ? `${countdown}s` : '发送验证码' }}
            </el-button>
          </div>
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
          <el-button type="primary" :loading="registering" @click="handleRegister">
            注册
          </el-button>
          <el-button type="text" @click="goLogin">返回登录</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { register, sendEmailCode } from '@/api/auth'

const router = useRouter()
const sending = ref(false)
const registering = ref(false)
const countdown = ref(0)
let timerId = null

const form = ref({
  username: '',
  password: '',
  email: '',
  code: ''
})

const handleSendCode = async () => {
  if (!form.value.email) {
    ElMessage.warning('请输入邮箱')
    return
  }
  sending.value = true
  try {
    await sendEmailCode({ email: form.value.email })
    ElMessage.success('验证码已发送')
    countdown.value = 120
    timerId = setInterval(() => {
      countdown.value -= 1
      if (countdown.value <= 0) {
        clearInterval(timerId)
        timerId = null
      }
    }, 1000)
  } catch (error) {
    console.error('发送验证码失败:', error)
  } finally {
    sending.value = false
  }
}

const handleRegister = async () => {
  if (!form.value.username || !form.value.password || !form.value.email || !form.value.code) {
    ElMessage.warning('请填写完整信息')
    return
  }
  registering.value = true
  try {
    await register({
      username: form.value.username,
      password: form.value.password,
      email: form.value.email,
      code: form.value.code
    })
    ElMessage.success('注册成功，请登录')
    router.push('/login')
  } catch (error) {
    console.error('注册失败:', error)
  } finally {
    registering.value = false
  }
}

const goLogin = () => {
  router.push('/login')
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
.register-page {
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

.register-card {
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

.code-row {
  display: flex;
  gap: 10px;
}

.code-row :deep(.el-input) {
  flex: 1;
}
</style>
