<template>
  <div class="pricing-page">
    <div class="page-header">
      <h2 class="page-title">会员套餐</h2>
      <p class="page-subtitle">升级会员，解锁全部AI功能</p>
    </div>
    
    <div v-loading="loading" class="pricing-cards">
      <el-row :gutter="24">
        <el-col :span="8" v-for="plan in plans" :key="plan.id">
          <el-card class="plan-card" :class="{ recommended: plan.plan_type === 'yearly' }" shadow="hover">
            <div class="plan-badge" v-if="plan.plan_type === 'yearly'">推荐</div>
            <div class="plan-header">
              <h3 class="plan-name">{{ plan.name }}</h3>
              <div class="plan-price">
                <span class="currency">¥</span>
                <span class="amount">{{ plan.price }}</span>
                <span class="period">/{{ plan.plan_type === 'monthly' ? '月' : plan.plan_type === 'yearly' ? '年' : '终身' }}</span>
              </div>
              <div class="original-price" v-if="plan.original_price">
                原价 ¥{{ plan.original_price }}
              </div>
            </div>
            
            <div class="plan-desc">{{ plan.description }}</div>
            
            <ul class="plan-features">
              <li v-for="(feature, index) in plan.features" :key="index">
                <el-icon color="#67c23a"><Check /></el-icon>
                {{ feature }}
              </li>
            </ul>
            
            <el-button 
              type="primary" 
              size="large" 
              class="plan-btn"
              :plain="plan.plan_type !== 'yearly'"
              @click="handleSelectPlan(plan)"
            >
              {{ plan.plan_type === 'lifetime' ? '立即购买' : '立即订阅' }}
            </el-button>
          </el-card>
        </el-col>
      </el-row>
    </div>
    
    <el-dialog v-model="paymentDialogVisible" title="选择支付方式" width="480px">
      <div class="payment-methods" v-if="selectedPlan">
        <div 
          class="payment-method wechat"
          :class="{ active: selectedPayment === 'wechat' }"
          @click="selectedPayment = 'wechat'"
        >
          <el-icon :size="32" color="#07c160"><ChatDotRound /></el-icon>
          <div class="method-info">
            <div class="method-name">微信支付</div>
            <div class="method-desc">推荐使用微信扫码支付</div>
          </div>
          <el-radio :model-value="selectedPayment" label="wechat" />
        </div>
        
        <div 
          class="payment-method alipay"
          :class="{ active: selectedPayment === 'alipay' }"
          @click="selectedPayment = 'alipay'"
        >
          <el-icon :size="32" color="#1677ff"><Wallet /></el-icon>
          <div class="method-info">
            <div class="method-name">支付宝</div>
            <div class="method-desc">使用支付宝账号支付</div>
          </div>
          <el-radio :model-value="selectedPayment" label="alipay" />
        </div>
      </div>
      
      <div class="payment-summary">
        <div class="summary-item">
          <span>套餐名称</span>
          <span>{{ selectedPlan?.name }}</span>
        </div>
        <div class="summary-item total">
          <span>应付金额</span>
          <span class="price">¥{{ selectedPlan?.price }}</span>
        </div>
      </div>
      
      <template #footer>
        <el-button @click="paymentDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="creatingOrder" @click="handleCreateOrder">
          确认支付
        </el-button>
      </template>
    </el-dialog>
    
    <el-dialog v-model="qrcodeDialogVisible" title="扫码支付" width="360px">
      <div class="qrcode-container" v-if="orderInfo">
        <div class="qrcode-img">
          <img :src="orderInfo.qrcode" alt="支付二维码" v-if="orderInfo.qrcode" />
          <div class="qrcode-placeholder" v-else>
            <el-icon :size="64" color="#c0c4cc"><Picture /></el-icon>
          </div>
        </div>
        <div class="amount-info">
          <div class="amount-label">支付金额</div>
          <div class="amount-value">¥{{ orderInfo.amount }}</div>
        </div>
        <div class="pay-tip">
          请使用{{ orderInfo.payment_method === 'wechat' ? '微信' : '支付宝' }}扫码支付
        </div>
        
        <div class="simulate-section" v-if="orderInfo.status === 'pending'">
          <el-divider>测试环境</el-divider>
          <el-button type="success" @click="handleSimulatePayment" :loading="simulating">
            模拟支付成功
          </el-button>
        </div>
      </div>
      
      <div class="payment-success" v-if="orderInfo?.status === 'paid'">
        <el-icon :size="64" color="#67c23a"><CircleCheck /></el-icon>
        <h3>支付成功！</h3>
        <p>您的会员已开通，请享受会员服务</p>
      </div>
      
      <template #footer>
        <el-button @click="qrcodeDialogVisible = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useUserStore } from '@/stores/user'
import { getMembershipPlans, createOrder, getOrderStatus, simulatePayment } from '@/api/payments'
import { ElMessage } from 'element-plus'
import { Check, ChatDotRound, Wallet, Picture, CircleCheck } from '@element-plus/icons-vue'

const userStore = useUserStore()

const plans = ref([])
const loading = ref(false)

const paymentDialogVisible = ref(false)
const selectedPlan = ref(null)
const selectedPayment = ref('wechat')
const creatingOrder = ref(false)

const qrcodeDialogVisible = ref(false)
const orderInfo = ref(null)
const simulating = ref(false)

let statusTimer = null

onMounted(() => {
  loadPlans()
})

async function loadPlans() {
  loading.value = true
  try {
    const data = await getMembershipPlans()
    plans.value = data.results || data
  } catch (e) {
    console.error('加载套餐失败', e)
  } finally {
    loading.value = false
  }
}

function handleSelectPlan(plan) {
  selectedPlan.value = plan
  selectedPayment.value = 'wechat'
  paymentDialogVisible.value = true
}

async function handleCreateOrder() {
  if (!selectedPlan.value) return
  
  creatingOrder.value = true
  try {
    const data = await createOrder({
      plan_id: selectedPlan.value.id,
      payment_method: selectedPayment.value
    })
    
    orderInfo.value = data
    paymentDialogVisible.value = false
    qrcodeDialogVisible.value = true
    
    startStatusCheck(data.order_id)
  } catch (e) {
    console.error('创建订单失败', e)
  } finally {
    creatingOrder.value = false
  }
}

function startStatusCheck(orderId) {
  if (statusTimer) {
    clearInterval(statusTimer)
  }
  
  let count = 0
  statusTimer = setInterval(async () => {
    count++
    if (count > 60) {
      clearInterval(statusTimer)
      return
    }
    
    try {
      const data = await getOrderStatus(orderId)
      if (data.status === 'paid') {
        orderInfo.value.status = 'paid'
        clearInterval(statusTimer)
        userStore.fetchProfile()
        ElMessage.success('支付成功')
      }
    } catch (e) {
      console.error('查询订单状态失败', e)
    }
  }, 3000)
}

async function handleSimulatePayment() {
  if (!orderInfo.value) return
  
  simulating.value = true
  try {
    await simulatePayment(orderInfo.value.order_id)
    orderInfo.value.status = 'paid'
    userStore.fetchProfile()
    ElMessage.success('模拟支付成功')
  } catch (e) {
    console.error('模拟支付失败', e)
  } finally {
    simulating.value = false
  }
}
</script>

<style scoped>
.pricing-page {
  padding: 0;
  max-width: 1000px;
  margin: 0 auto;
}

.page-header {
  text-align: center;
  margin-bottom: 40px;
}

.page-title {
  font-size: 32px;
  font-weight: 600;
  margin: 0 0 12px 0;
  color: #303133;
}

.page-subtitle {
  color: #909399;
  font-size: 16px;
  margin: 0;
}

.plan-card {
  position: relative;
  text-align: center;
  padding: 20px;
  transition: transform 0.3s;
}

.plan-card:hover {
  transform: translateY(-5px);
}

.plan-card.recommended {
  border: 2px solid #409EFF;
}

.plan-badge {
  position: absolute;
  top: -1px;
  right: -1px;
  background: linear-gradient(135deg, #409EFF, #67c23a);
  color: #fff;
  padding: 4px 16px;
  font-size: 12px;
  border-radius: 0 4px 0 8px;
}

.plan-header {
  padding: 20px 0;
  border-bottom: 1px solid #ebeef5;
}

.plan-name {
  font-size: 20px;
  font-weight: 600;
  margin: 0 0 16px 0;
  color: #303133;
}

.plan-price {
  display: flex;
  align-items: baseline;
  justify-content: center;
  gap: 4px;
  color: #409EFF;
}

.plan-price .currency {
  font-size: 20px;
}

.plan-price .amount {
  font-size: 40px;
  font-weight: 600;
}

.plan-price .period {
  font-size: 14px;
  color: #909399;
}

.original-price {
  font-size: 14px;
  color: #c0c4cc;
  text-decoration: line-through;
  margin-top: 8px;
}

.plan-desc {
  color: #606266;
  font-size: 14px;
  margin: 20px 0;
}

.plan-features {
  list-style: none;
  padding: 0;
  margin: 0 0 24px 0;
  text-align: left;
}

.plan-features li {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 0;
  font-size: 14px;
  color: #606266;
}

.plan-btn {
  width: 100%;
}

.payment-methods {
  display: flex;
  flex-direction: column;
  gap: 16px;
  margin-bottom: 24px;
}

.payment-method {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 16px;
  border: 2px solid #ebeef5;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
}

.payment-method:hover {
  border-color: #dcdfe6;
}

.payment-method.active {
  border-color: #409EFF;
  background: #ecf5ff;
}

.method-info {
  flex: 1;
}

.method-name {
  font-size: 16px;
  font-weight: 500;
  color: #303133;
  margin-bottom: 4px;
}

.method-desc {
  font-size: 13px;
  color: #909399;
}

.payment-summary {
  background: #f5f7fa;
  padding: 16px;
  border-radius: 8px;
}

.summary-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 0;
  font-size: 14px;
  color: #606266;
}

.summary-item.total {
  padding-top: 12px;
  border-top: 1px solid #ebeef5;
  font-size: 16px;
  color: #303133;
}

.summary-item .price {
  font-size: 24px;
  font-weight: 600;
  color: #f56c6c;
}

.qrcode-container {
  text-align: center;
  padding: 20px 0;
}

.qrcode-img {
  width: 200px;
  height: 200px;
  margin: 0 auto 20px;
  border: 1px solid #ebeef5;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.qrcode-img img {
  width: 100%;
  height: 100%;
  object-fit: contain;
}

.qrcode-placeholder {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f5f7fa;
}

.amount-info {
  margin-bottom: 12px;
}

.amount-label {
  font-size: 14px;
  color: #909399;
  margin-bottom: 8px;
}

.amount-value {
  font-size: 32px;
  font-weight: 600;
  color: #f56c6c;
}

.pay-tip {
  color: #606266;
  font-size: 14px;
}

.simulate-section {
  margin-top: 20px;
}

.payment-success {
  text-align: center;
  padding: 40px 0;
  color: #67c23a;
}

.payment-success h3 {
  font-size: 20px;
  margin: 16px 0 8px;
  color: #303133;
}

.payment-success p {
  color: #909399;
  margin: 0;
}
</style>
