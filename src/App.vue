<template>
  <el-container class="app-container">
    <el-header class="app-header">
      <div class="header-content">
        <div class="logo">
          <el-icon :size="24"><Document /></el-icon>
          <span>错题分析与训练系统</span>
        </div>
        <!-- 移动端菜单按钮 -->
        <el-button
          type="text"
          class="mobile-menu-btn"
          @click="toggleMobileMenu"
        >
          <el-icon :size="24"><Menu /></el-icon>
        </el-button>
        <!-- 桌面端菜单 -->
        <el-menu
          :default-active="activeMenu"
          mode="horizontal"
          router
          class="header-menu desktop-menu"
          v-if="isAuthed"
        >
          <el-menu-item index="/mistakes">错题管理</el-menu-item>
          <el-menu-item index="/analysis">错题分析</el-menu-item>
          <el-menu-item index="/practice">训练推荐</el-menu-item>
          <el-menu-item index="/profile">学生画像</el-menu-item>
          <el-menu-item index="/students">学生管理</el-menu-item>
          <el-menu-item index="/tags">标签管理</el-menu-item>
        </el-menu>
        <!-- 移动端菜单 -->
        <el-menu
          v-if="showMobileMenu && isAuthed"
          :default-active="activeMenu"
          mode="vertical"
          router
          class="header-menu mobile-menu"
          @close="showMobileMenu = false"
        >
          <el-menu-item index="/mistakes">错题管理</el-menu-item>
          <el-menu-item index="/analysis">错题分析</el-menu-item>
          <el-menu-item index="/practice">训练推荐</el-menu-item>
          <el-menu-item index="/profile">学生画像</el-menu-item>
          <el-menu-item index="/students">学生管理</el-menu-item>
          <el-menu-item index="/tags">标签管理</el-menu-item>
        </el-menu>
        <div class="header-actions" v-if="isAuthed">
          <el-button size="small" @click="handleLogout">退出</el-button>
        </div>
      </div>
    </el-header>
    <el-main class="app-main">
      <router-view />
    </el-main>
  </el-container>
</template>

<script setup>
import { computed, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { Document, Menu } from '@element-plus/icons-vue'

const route = useRoute()
const router = useRouter()
const activeMenu = computed(() => route.path)

// 移动端菜单状态管理
const showMobileMenu = ref(false)
const toggleMobileMenu = () => {
  showMobileMenu.value = !showMobileMenu.value
}

const isAuthed = ref(!!localStorage.getItem('token'))
watch(
  () => route.path,
  () => {
    isAuthed.value = !!localStorage.getItem('token')
  }
)

const handleLogout = () => {
  localStorage.removeItem('token')
  localStorage.removeItem('userId')
  localStorage.removeItem('username')
  isAuthed.value = false
  router.push('/login')
}
</script>

<style lang="scss" scoped>
.app-container {
  height: 100vh;
}

.app-header {
  background: #fff;
  border-bottom: 1px solid #e4e7ed;
  padding: 0;
  position: relative;
  
  .header-content {
    display: flex;
    align-items: center;
    justify-content: space-between;
    height: 100%;
    max-width: 1400px;
    margin: 0 auto;
    padding: 0 20px;
    
    .logo {
      display: flex;
      align-items: center;
      gap: 8px;
      font-size: 18px;
      font-weight: bold;
      color: #409eff;
      
      @media (max-width: 768px) {
        font-size: 16px;
        
        span {
          display: none;
        }
      }
    }
    
    .mobile-menu-btn {
      display: none;
      
      @media (max-width: 768px) {
        display: block;
      }
    }
    
    .header-menu {
      border-bottom: none;
      
      &.desktop-menu {
        display: flex;
        flex: 1;
        justify-content: flex-end;
        
        @media (max-width: 768px) {
          display: none;
        }
      }
      
      &.mobile-menu {
        display: none;
        position: absolute;
        top: 100%;
        left: 0;
        right: 0;
        background: #fff;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
        z-index: 100;
        
        @media (max-width: 768px) {
          display: block;
        }
      }
    }

    .header-actions {
      display: flex;
      align-items: center;
      gap: 10px;
      margin-left: 12px;
    }
  }
}

.app-main {
  background: #f5f7fa;
  padding: 20px;
  overflow-y: auto;
  
  @media (max-width: 768px) {
    padding: 10px;
  }
}
</style>


