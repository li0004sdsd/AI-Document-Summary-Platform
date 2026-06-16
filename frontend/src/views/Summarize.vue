<template>
  <div class="summarize-page">
    <div v-loading="loading">
      <div class="page-header">
        <el-button @click="goBack" :icon="ArrowLeft">返回</el-button>
        <h2 class="page-title">AI文档总结</h2>
      </div>
      
      <el-row :gutter="24">
        <el-col :span="6">
          <el-card class="doc-card card-shadow">
            <h3 class="card-title">文档信息</h3>
            <div class="doc-item">
              <span class="label">文档名称：</span>
              <span class="value text-ellipsis" :title="document?.title">{{ document?.title }}</span>
            </div>
            <div class="doc-item">
              <span class="label">页数：</span>
              <span class="value">{{ document?.page_count }} 页</span>
            </div>
          </el-card>
          
          <el-card class="type-card card-shadow" style="margin-top: 20px;">
            <h3 class="card-title">总结类型</h3>
            <el-radio-group v-model="summaryType" style="width: 100%;">
              <el-radio value="standard" border style="display: block; margin-bottom: 12px;">
              <div class="type-label">标准总结</div>
              <div class="type-desc">简明扼要的总结</div>
            </el-radio>
              <el-radio value="detailed" border style="display: block; margin-bottom: 12px;">
              <div class="type-label">详细总结</div>
              <div class="type-desc">详细分段落阐述</div>
            </el-radio>
              <el-radio value="bullet" border style="display: block;">
              <div class="type-label">要点总结</div>
              <div class="type-desc">要点列表形式</div>
            </el-radio>
            </el-radio-group>
            
            <el-button 
              type="primary" 
              style="width: 100%; margin-top: 20px;"
              :loading="summarizing"
              @click="handleSummarize"
            >
              <el-icon><MagicStick /></el-icon>
              开始总结
            </el-button>
          </el-card>
        </el-col>
        
        <el-col :span="18">
          <el-card class="result-card card-shadow">
            <h3 class="card-title">
              总结结果
              <span class="tip" v-if="userStore.isVip">
                <el-tag type="warning" size="small">会员</el-tag>
              </span>
              <span class="tip" v-else>
                今日剩余 {{ freeCount }} 次免费机会
              </span>
            </h3>
            
            <div v-if="!summary && !summarizing" class="summary-content">
              <div class="summary-text" v-html="formattedSummary"></div>
            </div>
            
            <div v-else-if="summarizing" class="summary-loading">
              <el-icon class="is-loading" :size="48" color="#409EFF">
                <Loading />
              </el-icon>
              <p>AI正在分析文档，请稍候...</p>
            </div>
            
            <div v-else class="summary-placeholder">
              <el-icon :size="64" color="#c0c4cc"><Document /></el-icon>
              <p>选择总结类型，点击开始总结</p>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getDocument } from '@/api/documents'
import { summarizeDocument } from '@/api/ai'
import { useUserStore } from '@/stores/user'
import { ElMessage } from 'element-plus'
import { ArrowLeft, Document, MagicStick, Loading } from '@element-plus/icons-vue'
import { marked } from 'marked'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const document = ref(null)
const summary = ref('')
const summaryType = ref('standard')
const loading = ref(false)
const summarizing = ref(false)

const freeCount = computed(() => {
  const used = userStore.profile?.daily_usage_count || 0
  return Math.max(0, 3 - used)
})

const formattedSummary = computed(() => {
  if (!summary.value) return ''
  try {
    return marked(summary.value)
  } catch (e) {
    return summary.value.replace(/\n/g, '<br>')
  }
})

onMounted(() => {
  loadDocument()
})

async function loadDocument() {
  loading.value = true
  try {
    const data = await getDocument(route.params.id)
    document.value = data
  } catch (e) {
    console.error('加载文档失败', e)
  } finally {
    loading.value = false
  }
}

async function handleSummarize() {
  if (!document.value) return
  
  summarizing.value = true
  try {
    const data = await summarizeDocument({
      document_id: document.value.id,
      summary_type: summaryType.value
    })
    summary.value = data.content
    userStore.fetchProfile()
    ElMessage.success('总结完成')
  } catch (e) {
    console.error('总结失败', e)
  } finally {
    summarizing.value = false
  }
}

function goBack() {
  router.back()
}
</script>

<style scoped>
.summarize-page {
  padding: 0;
}

.page-header {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 24px;
}

.page-title {
  font-size: 20px;
  font-weight: 600;
  margin: 0;
  color: #303133;
}

.card-title {
  font-size: 16px;
  font-weight: 500;
  margin: 0 0 20px 0;
  padding-bottom: 12px;
  border-bottom: 1px solid #ebeef5;
  color: #303133;
}

.tip {
  font-size: 12px;
  color: #909399;
  font-weight: normal;
  margin-left: 12px;
}

.doc-card, .type-card {
  padding: 20px;
}

.doc-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 0;
  font-size: 14px;
}

.doc-item .label {
  color: #909399;
}

.doc-item .value {
  color: #303133;
  font-weight: 500;
  max-width: 150px;
}

.type-label {
  font-size: 14px;
  font-weight: 500;
  color: #303133;
}

.type-desc {
  font-size: 12px;
  color: #909399;
  margin-top: 4px;
}

.result-card {
  padding: 20px;
  min-height: 500px;
}

.summary-content {
  line-height: 1.8;
  color: #606266;
}

.summary-text {
  font-size: 14px;
}

.summary-text :deep(h1),
.summary-text :deep(h2),
.summary-text :deep(h3) {
  margin: 16px 0 8px;
  color: #303133;
}

.summary-text :deep(p) {
  margin: 8px 0;
}

.summary-text :deep(ul),
.summary-text :deep(ol) {
  padding-left: 20px;
  margin: 8px 0;
}

.summary-text :deep(li) {
  margin: 4px 0;
}

.summary-text :deep(strong) {
  color: #303133;
}

.summary-loading {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 100px 0;
  gap: 16px;
  color: #909399;
}

.summary-loading p {
  margin: 0;
}

.is-loading {
  animation: rotating 2s linear infinite;
}

@keyframes rotating {
  from {
    transform: rotate(0deg);
  }
  to {
    transform: rotate(360deg);
  }
}

.summary-placeholder {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 100px 0;
  color: #c0c4cc;
  gap: 16px;
}

.summary-placeholder p {
  margin: 0;
}
</style>
