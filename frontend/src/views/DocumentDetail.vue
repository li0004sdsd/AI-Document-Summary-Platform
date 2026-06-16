<template>
  <div class="document-detail-page">
    <div v-loading="loading">
      <div class="page-header">
        <el-button @click="goBack" :icon="ArrowLeft">返回</el-button>
        <h2 class="page-title">{{ document?.title || '文档详情' }}</h2>
      </div>
      
      <el-row :gutter="24" v-if="document">
        <el-col :span="8">
          <el-card class="info-card card-shadow">
            <div class="doc-icon-large">
              <el-icon :size="64" color="#409EFF"><Document /></el-icon>
            </div>
            <div class="doc-title-large">{{ document.title }}</div>
            
            <el-divider />
            
            <div class="info-item">
              <span class="label">文件大小：</span>
              <span class="value">{{ document.file_size_display }}</span>
            </div>
            <div class="info-item">
              <span class="label">页数：</span>
              <span class="value">{{ document.page_count }} 页</span>
            </div>
            <div class="info-item">
              <span class="label">状态：</span>
              <el-tag :type="getStatusType(document.status)" size="small">
                {{ getStatusText(document.status) }}
              </el-tag>
            </div>
            <div class="info-item">
              <span class="label">上传时间：</span>
              <span class="value">{{ formatDate(document.created_at) }}</span>
            </div>
            
            <el-divider />
            
            <div class="action-buttons">
              <el-button type="primary" @click="goToSummarize" :disabled="document.status !== 'parsed'" style="width: 100%; margin-bottom: 12px;">
                <el-icon><MagicStick /></el-icon>
                AI总结
              </el-button>
              <el-button type="success" @click="goToChat" :disabled="document.status !== 'parsed'" style="width: 100%; margin-bottom: 12px;">
                <el-icon><ChatDotRound /></el-icon>
                文档问答
              </el-button>
              <el-button @click="downloadDoc" style="width: 100%;">
                <el-icon><Download /></el-icon>
                下载文档
              </el-button>
            </div>
          </el-card>
        </el-col>
        
        <el-col :span="16">
          <el-card class="content-card card-shadow">
            <h3 class="card-title">文档内容预览</h3>
            <div v-if="document.status === 'parsed'" class="content-preview">
              <div class="content-text">{{ document.content?.substring(0, 3000) }}</div>
              <div v-if="document.content?.length > 3000" class="content-more">
                <el-button type="primary" text @click="showAllContent = !showAllContent">
                  {{ showAllContent ? '收起' : '展开全部' }}
                </el-button>
              </div>
              <div v-if="showAllContent" class="content-text">
                {{ document.content?.substring(3000) }}
              </div>
            </div>
            <div v-else-if="document.status === 'parsing'" class="content-placeholder">
              <el-icon :size="48" color="#e6a23c"><Loading /></el-icon>
              <p>文档解析中，请稍候...</p>
            </div>
            <div v-else-if="document.status === 'failed'" class="content-placeholder">
              <el-icon :size="48" color="#f56c6c"><Warning /></el-icon>
              <p>文档解析失败</p>
              <el-button type="primary" @click="handleReparse">重新解析</el-button>
            </div>
            <div v-else class="content-placeholder">
              <el-icon :size="48" color="#909399"><Document /></el-icon>
              <p>等待解析...</p>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getDocument, reparseDocument } from '@/api/documents'
import { ElMessage } from 'element-plus'
import { 
  ArrowLeft, Document, MagicStick, ChatDotRound, 
  Download, Loading, Warning 
} from '@element-plus/icons-vue'

const route = useRoute()
const router = useRouter()

const document = ref(null)
const loading = ref(false)
const showAllContent = ref(false)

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

function getStatusType(status) {
  const map = {
    uploaded: 'info',
    parsing: 'warning',
    parsed: 'success',
    failed: 'danger'
  }
  return map[status] || 'info'
}

function getStatusText(status) {
  const map = {
    uploaded: '已上传',
    parsing: '解析中',
    parsed: '已解析',
    failed: '解析失败'
  }
  return map[status] || status
}

function formatDate(dateStr) {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  return date.toLocaleString('zh-CN')
}

function goBack() {
  router.back()
}

function goToSummarize() {
  router.push(`/summarize/${document.value.id}`)
}

function goToChat() {
  router.push(`/chat/${document.value.id}`)
}

function downloadDoc() {
  if (document.value?.file_url) {
    window.open(document.value.file_url, '_blank')
  }
}

async function handleReparse() {
  try {
    await reparseDocument(document.value.id)
    ElMessage.success('重新解析中')
    setTimeout(() => {
      loadDocument()
    }, 2000)
  } catch (e) {
    console.error('重新解析失败', e)
  }
}
</script>

<style scoped>
.document-detail-page {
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

.info-card {
  padding: 20px;
  text-align: center;
}

.doc-icon-large {
  padding: 30px 0;
  background: #ecf5ff;
  border-radius: 8px;
  margin-bottom: 16px;
}

.doc-title-large {
  font-size: 18px;
  font-weight: 500;
  color: #303133;
  margin-bottom: 16px;
  word-break: break-all;
}

.info-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 0;
  font-size: 14px;
}

.info-item .label {
  color: #909399;
}

.info-item .value {
  color: #303133;
  font-weight: 500;
}

.action-buttons {
  margin-top: 20px;
}

.content-card {
  padding: 20px;
  min-height: 500px;
}

.card-title {
  font-size: 16px;
  font-weight: 500;
  margin: 0 0 20px 0;
  padding-bottom: 12px;
  border-bottom: 1px solid #ebeef5;
  color: #303133;
}

.content-preview {
  line-height: 1.8;
  color: #606266;
  font-size: 14px;
}

.content-text {
  white-space: pre-wrap;
  word-break: break-all;
}

.content-more {
  text-align: center;
  margin-top: 16px;
}

.content-placeholder {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px 0;
  color: #909399;
  gap: 16px;
}

.content-placeholder p {
  margin: 0;
}
</style>
