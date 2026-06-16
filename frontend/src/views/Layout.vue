<template>
  <el-container class="layout-container">
    <el-aside width="220px" class="sidebar">
      <div class="logo">
        <el-icon :size="32" color="#409EFF"><Document /></el-icon>
        <span class="logo-text">AI文档总结</span>
      </div>
      <el-menu
        :default-active="activeMenu"
        class="menu"
        router
        background-color="transparent"
        text-color="#333"
        active-text-color="#409EFF"
      >
        <el-menu-item index="/documents">
          <el-icon><Folder /></el-icon>
          <span>我的文档</span>
        </el-menu-item>
        <el-menu-item index="/upload">
          <el-icon><Upload /></el-icon>
          <span>上传文档</span>
        </el-menu-item>
        <el-menu-item index="/history">
          <el-icon><Clock /></el-icon>
          <span>历史记录</span>
        </el-menu-item>
        <el-menu-item index="/pricing">
          <el-icon><Wallet /></el-icon>
          <span>会员套餐</span>
        </el-menu-item>
      </el-menu>
      
      <div class="user-info" v-if="userStore.userInfo">
        <el-avatar :size="40">{{ userStore.userInfo.username.charAt(0).toUpperCase() }}</el-avatar>
        <div class="user-detail">
          <div class="username">{{ userStore.userInfo.username }}</div>
          <div class="vip-tag" v-if="userStore.isVip">
            <el-icon><Star /></el-icon>
            会员
          </div>
          <div class="vip-tag free" v-else>
            免费用户
          </div>
        </div>
        <el-dropdown @command="handleCommand">
          <el-icon class="more-icon"><MoreFilled /></el-icon>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item command="profile">个人中心</el-dropdown-item>
              <el-dropdown-item command="logout" divided>退出登录</el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </div>
    </el-aside>
    
    <el-container>
      <el-header class="header">
        <div class="header-title">{{ pageTitle }}</div>
        <div class="header-actions">
          <el-button type="primary" plain @click="goToPricing" v-if="!userStore.isVip">
            <el-icon><Star /></el-icon>
            升级会员
          </el-button>
        </div>
      </el-header>
      <el-main class="main-content">
        <router-view v-slot="{ Component }">
          <transition name="fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { ElMessage, ElMessageBox } from 'element-plus'
import { logout as apiLogout } from '@/api/auth'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const activeMenu = computed(() => route.path)
const pageTitle = computed(() => route.meta.title || 'AI文档总结平台')

onMounted(() => {
  if (userStore.isLoggedIn) {
    userStore.fetchUserInfo()
    userStore.fetchProfile()
  }
})

function handleCommand(command) {
  if (command === 'profile') {
    router.push('/profile')
  } else if (command === 'logout') {
    ElMessageBox.confirm('确定要退出登录吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    }).then(async () => {
      try {
        await apiLogout()
      } catch (e) {}
      userStore.logout()
      router.push('/login')
      ElMessage.success('已退出登录')
    }).catch(() => {})
  }
}

function goToPricing() {
  router.push('/pricing')
}
</script>

<style scoped>
.layout-container {
  height: 100vh;
}

.sidebar {
  background: #fff;
  border-right: 1px solid #e4e7ed;
  display: flex;
  flex-direction: column;
}

.logo {
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  border-bottom: 1px solid #e4e7ed;
}

.logo-text {
  font-size: 18px;
  font-weight: 600;
  color: #303133;
}

.menu {
  flex: 1;
  border-right: none;
  padding: 10px 0;
}

.menu :deep(.el-menu-item) {
  height: 50px;
  line-height: 50px;
}

.user-info {
  padding: 15px;
  border-top: 1px solid #e4e7ed;
  display: flex;
  align-items: center;
  gap: 12px;
}

.user-detail {
  flex: 1;
  min-width: 0;
}

.username {
  font-size: 14px;
  font-weight: 500;
  color: #303133;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.vip-tag {
  font-size: 12px;
  color: #e6a23c;
  display: flex;
  align-items: center;
  gap: 4px;
  margin-top: 4px;
}

.vip-tag.free {
  color: #909399;
}

.more-icon {
  cursor: pointer;
  color: #909399;
}

.header {
  background: #fff;
  border-bottom: 1px solid #e4e7ed;
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 60px;
  padding: 0 24px;
}

.header-title {
  font-size: 18px;
  font-weight: 600;
  color: #303133;
}

.main-content {
  padding: 24px;
  overflow-y: auto;
  background: #f5f7fa;
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.2s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
