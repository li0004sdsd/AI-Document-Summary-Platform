<template>
  <div class="profile-page">
    <h2 class="page-title">个人中心</h2>
    
    <el-row :gutter="24">
      <el-col :span="8">
        <el-card class="user-card card-shadow">
          <div class="user-avatar">
            <el-avatar :size="80">{{ userStore.userInfo?.username?.charAt(0).toUpperCase() }}</el-avatar>
            <div class="vip-badge" v-if="userStore.isVip">
              <el-icon><Star /></el-icon>
              VIP
            </div>
          </div>
          <div class="username">{{ userStore.userInfo?.username }}</div>
          <div class="user-email">{{ userStore.userInfo?.email }}</div>
          
          <el-divider />
          
          <div class="user-stats">
            <div class="stat-item">
              <div class="stat-value">{{ docCount }}</div>
              <div class="stat-label">文档数</div>
            </div>
            <div class="stat-item">
              <div class="stat-value">{{ userStore.profile?.daily_usage_count || 0 }}</div>
              <div class="stat-label">今日使用</div>
            </div>
          </div>
          
          <div class="vip-section" v-if="!userStore.isVip">
            <el-button type="warning" style="width: 100%;" @click="goToPricing">
              <el-icon><Star /></el-icon>
              升级会员
            </el-button>
          </div>
          <div class="vip-section vip" v-else>
            <el-tag type="warning" size="large">
              <el-icon><Star /></el-icon>
              会员有效期至 {{ formatDate(userStore.profile?.vip_expire_date) }}
            </el-tag>
          </div>
        </el-card>
      </el-col>
      
      <el-col :span="16">
        <el-card class="form-card card-shadow">
          <h3 class="card-title">基本信息</h3>
          <el-form :model="profileForm" label-width="100px">
            <el-form-item label="用户名">
              <el-input v-model="profileForm.username" disabled />
            </el-form-item>
            <el-form-item label="邮箱">
              <el-input v-model="profileForm.email" disabled />
            </el-form-item>
            <el-form-item label="手机号">
              <el-input v-model="profileForm.phone" placeholder="请输入手机号" />
            </el-form-item>
          </el-form>
          
          <el-divider />
          
          <h3 class="card-title">修改密码</h3>
          <el-form :model="passwordForm" label-width="100px" ref="passwordFormRef">
            <el-form-item label="原密码" prop="old_password">
              <el-input v-model="passwordForm.old_password" type="password" show-password />
            </el-form-item>
            <el-form-item label="新密码" prop="new_password">
              <el-input v-model="passwordForm.new_password" type="password" show-password />
            </el-form-item>
            <el-form-item label="确认密码" prop="confirm_password">
              <el-input v-model="passwordForm.confirm_password" type="password" show-password />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="handleChangePassword" :loading="changingPassword">
                确认修改
              </el-button>
            </el-form-item>
          </el-form>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { updateProfile, changePassword } from '@/api/auth'
import { getDocuments } from '@/api/documents'
import { ElMessage } from 'element-plus'
import { Star } from '@element-plus/icons-vue'

const router = useRouter()
const userStore = useUserStore()

const docCount = ref(0)
const changingPassword = ref(false)
const passwordFormRef = ref(null)

const profileForm = reactive({
  username: '',
  email: '',
  phone: ''
})

const passwordForm = reactive({
  old_password: '',
  new_password: '',
  confirm_password: ''
})

onMounted(() => {
  loadUserInfo()
  loadDocCount()
})

function loadUserInfo() {
  if (userStore.userInfo) {
    profileForm.username = userStore.userInfo.username
    profileForm.email = userStore.userInfo.email
  }
  if (userStore.profile) {
    profileForm.phone = userStore.profile.phone || ''
  }
}

async function loadDocCount() {
  try {
    const data = await getDocuments({ page_size: 1 })
    docCount.value = data.count || 0
  } catch (e) {
    console.error('获取文档数量失败', e)
  }
}

function formatDate(dateStr) {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  return date.toLocaleDateString('zh-CN')
}

function goToPricing() {
  router.push('/pricing')
}

async function handleChangePassword() {
  if (!passwordForm.old_password || !passwordForm.new_password || !passwordForm.confirm_password) {
    ElMessage.warning('请填写完整的密码信息')
    return
  }
  
  if (passwordForm.new_password !== passwordForm.confirm_password) {
    ElMessage.warning('两次输入的新密码不一致')
    return
  }
  
  if (passwordForm.new_password.length < 6) {
    ElMessage.warning('新密码长度不能少于6位')
    return
  }
  
  changingPassword.value = true
  try {
    await changePassword({
      old_password: passwordForm.old_password,
      new_password: passwordForm.new_password,
      confirm_password: passwordForm.confirm_password
    })
    ElMessage.success('密码修改成功')
    passwordForm.old_password = ''
    passwordForm.new_password = ''
    passwordForm.confirm_password = ''
  } catch (e) {
    console.error('修改密码失败', e)
  } finally {
    changingPassword.value = false
  }
}
</script>

<style scoped>
.profile-page {
  padding: 0;
}

.page-title {
  font-size: 24px;
  font-weight: 600;
  margin: 0 0 24px 0;
  color: #303133;
}

.user-card {
  padding: 20px;
  text-align: center;
}

.user-avatar {
  position: relative;
  display: inline-block;
  margin-bottom: 16px;
}

.vip-badge {
  position: absolute;
  bottom: -4px;
  right: -8px;
  background: linear-gradient(135deg, #e6a23c, #f56c6c);
  color: #fff;
  padding: 2px 8px;
  font-size: 12px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  gap: 2px;
}

.username {
  font-size: 20px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 8px;
}

.user-email {
  font-size: 14px;
  color: #909399;
}

.user-stats {
  display: flex;
  justify-content: space-around;
  margin: 20px 0;
}

.stat-item {
  text-align: center;
}

.stat-value {
  font-size: 24px;
  font-weight: 600;
  color: #409EFF;
  margin-bottom: 4px;
}

.stat-label {
  font-size: 13px;
  color: #909399;
}

.vip-section {
  margin-top: 20px;
}

.vip-section.vip {
  text-align: center;
}

.form-card {
  padding: 20px;
}

.card-title {
  font-size: 16px;
  font-weight: 500;
  margin: 0 0 20px 0;
  color: #303133;
}
</style>
