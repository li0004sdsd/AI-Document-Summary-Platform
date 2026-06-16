<template>
  <div class="history-page">
    <h2 class="page-title">历史记录</h2>
    
    <el-tabs v-model="activeTab" class="history-tabs">
      <el-tab-pane label="AI总结" name="summaries">
        <div v-loading="loadingSummaries" class="summary-list">
          <el-empty v-if="!loadingSummaries && summaries.length === 0" description="暂无总结记录" />
          
          <el-card v-for="item in summaries" :key="item.id" class="summary-item card-shadow" shadow="hover">
            <div class="summary-header">
              <el-icon color="#409EFF"><MagicStick /></el-icon>
              <span class="doc-title">{{ item.document_title }}</span>
              <el-tag size="small" type="primary">{{ getSummaryType(item.summary_type) }}</el-tag>
              <span class="summary-time">{{ formatDate(item.created_at) }}</span>
            </div>
            <div class="summary-content" @click="viewSummary(item)">
              {{ item.content?.substring(0, 200) }}{{ item.content?.length > 200 ? '...' : '' }}
            </div>
            <div class="summary-footer">
              <el-button type="primary" text @click="viewSummary(item)">
                查看详情
              </el-button>
            </div>
          </el-card>
          
          <div class="pagination" v-if="summaries.length > 0">
            <el-pagination
              v-model:current-page="summaryPage"
              v-model:page-size="pageSize"
              :total="summaryTotal"
              layout="prev, pager, next"
              @current-change="loadSummaries"
            />
          </div>
        </div>
      </el-tab-pane>
      
      <el-tab-pane label="问答会话" name="chats">
        <div v-loading="loadingChats" class="chat-list">
          <el-empty v-if="!loadingChats && chatSessions.length === 0" description="暂无问答记录" />
          
          <el-card v-for="item in chatSessions" :key="item.session_id" class="chat-item card-shadow" shadow="hover" @click="goToChat(item)">
            <div class="chat-header">
              <el-icon color="#67c23a"><ChatDotRound /></el-icon>
              <span class="doc-title">{{ item.document_title }}</span>
              <span class="chat-time">{{ formatDate(item.updated_at) }}</span>
            </div>
            <div class="chat-preview">
              {{ item.last_message }}
            </div>
          </el-card>
        </div>
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getSummaries, getChatSessions } from '@/api/ai'
import { ElMessage } from 'element-plus'
import { MagicStick, ChatDotRound } from '@element-plus/icons-vue'

const router = useRouter()

const activeTab = ref('summaries')
const summaries = ref([])
const summaryPage = ref(1)
const pageSize = ref(10)
const summaryTotal = ref(0)
const loadingSummaries = ref(false)

const chatSessions = ref([])
const loadingChats = ref(false)

onMounted(() => {
  loadSummaries()
  loadChatSessions()
})

async function loadSummaries() {
  loadingSummaries.value = true
  try {
    const data = await getSummaries({ page: summaryPage.value, page_size: pageSize.value })
    summaries.value = data.results || data
    summaryTotal.value = data.count || data.length
  } catch (e) {
    console.error('加载总结记录失败', e)
  } finally {
    loadingSummaries.value = false
  }
}

async function loadChatSessions() {
  loadingChats.value = true
  try {
    const data = await getChatSessions()
    chatSessions.value = data
  } catch (e) {
    console.error('加载问答记录失败', e)
  } finally {
    loadingChats.value = false
  }
}

function getSummaryType(type) {
  const map = {
    standard: '标准总结',
    detailed: '详细总结',
    bullet: '要点总结'
  }
  return map[type] || type
}

function formatDate(dateStr) {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  return date.toLocaleString('zh-CN')
}

function viewSummary(item) {
  router.push(`/summarize/${item.document}`)
}

function goToChat(item) {
  router.push(`/chat/${item.document_id}`)
}
</script>

<style scoped>
.history-page {
  padding: 0;
}

.page-title {
  font-size: 24px;
  font-weight: 600;
  margin: 0 0 24px 0;
  color: #303133;
}

.history-tabs {
  background: #fff;
  padding: 0 20px;
  border-radius: 8px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.summary-list, .chat-list {
  min-height: 300px;
  padding: 20px 0;
}

.summary-item, .chat-item {
  margin-bottom: 16px;
  cursor: pointer;
}

.summary-header, .chat-header {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 12px;
}

.doc-title {
  flex: 1;
  font-size: 16px;
  font-weight: 500;
  color: #303133;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.summary-time, .chat-time {
  font-size: 12px;
  color: #909399;
}

.summary-content {
  color: #606266;
  font-size: 14px;
  line-height: 1.6;
  margin-bottom: 12px;
  cursor: pointer;
}

.summary-footer {
  text-align: right;
  padding-top: 12px;
  border-top: 1px solid #ebeef5;
}

.chat-preview {
  color: #606266;
  font-size: 14px;
  line-height: 1.6;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
}

.pagination {
  display: flex;
  justify-content: center;
  margin-top: 24px;
}
</style>
