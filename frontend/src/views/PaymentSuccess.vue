<template>
  <div class="payment-success-page">
    <el-result
      icon="success"
      title="支付成功"
      sub-title="您的会员已开通，尽情享用全部功能吧"
    >
      <template #extra>
        <el-button type="primary" @click="goToDocuments">去使用</el-button>
        <el-button @click="goToProfile">查看会员状态</el-button>
      </template>
    </el-result>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'

const router = useRouter()

function goToDocuments() {
  router.push('/documents')
}

function goToProfile() {
  router.push('/profile')
}
</script>

<style scoped>
.payment-success-page {
  min-height: 60vh;
  display: flex;
  align-items: center;
  justify-content: center;
}
</style>
