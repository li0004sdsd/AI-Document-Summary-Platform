<template>
  <div class="chat-page">
    <el-container class="chat-container">
      <el-aside width="260px" class="chat-sidebar">
        <div class="sidebar-header">
          <h3 class="sidebar-title">会话列表</h3>
          <el-button type="primary" size="small" :icon="Plus" @click="createNewChat">
            新建会话
          </el-button>
        </div>
        <div class="session-list">
          <div
            v-for="session in sessions"
            :key="session.session_id"
            class="session-item"
            :class="{ active: currentSessionId === session.session_id }"
            @click="switchSession(session.session_id)"
          >
            <el-icon><ChatDotRound /></el-icon>
            <div class="session-info">
              <div class="session-title text-ellipsis">{{ session.last_message || '新会话' }}</div>
              <div class="session-time">{{ formatDate(session.updated_at) }}</div>
            </div>
          </div>
          <el-empty v-if="sessions.length === 0" description="暂无会话" :image-size="80" />
        </div>
      </el-aside>
      
      <el-container>
        <el-header class="chat-header">
          <div class="header-left">
            <el-button @click="goBack" :icon="ArrowLeft" circle size="small" />
            <span class="doc-title">{{ document?.title || '文档问答' }}</span>
          </div>
          <div class="header-right">
            <span class="tip" v-if="userStore.isVip">
              <el-tag type="warning" size="small">会员</el-tag>
            </span>
            <span class="tip" v-else>
              今日剩余 {{ freeCount }} 次免费机会
            </span>
          </div>
        </el-header>
        
        <el-main class="chat-main">
          <div ref="messagesContainer" class="messages-container">
            <div class="message" v-if="messages.length === 0">
              <div class="welcome">
                <el-icon :size="48" color="#409EFF"><ChatDotRound /></el-icon>
                <h3>欢迎使用文档问答</h3>
                <p>请输入您的问题，我会基于文档内容为您解答</p>
              </div>
            </div>
            
            <div v-for="msg in messages" :key="msg.id" class="message" :class="msg.role">
              <div class="avatar">
                <el-icon v-if="msg.role === 'user'"><User /></el-icon>
                <el-icon v-else color="#409EFF"><Tools /></el-icon>
              </div>
              <div class="message-content">
                <div class="message-bubble" v-html="formatMessage(msg.content)"></div>
              </div>
            </div>
            
            <div class="message assistant" v-if="loading">
              <div class="avatar">
                <el-icon color="#409EFF"><Tools /></el-icon>
              </div>
              <div class="message-content">
                <div class="message-bubble typing">
                  <span></span>
                  <span></span>
                  <span></span>
                </div>
              </div>
            </div>
          </div>
        </el-main>
        
        <el-footer class="chat-footer">
          <div class="input-area">
            <el-input
              v-model="inputMessage"
              type="textarea"
              :rows="2"
              placeholder="请输入您的问题..."
              resize="none"
              @keydown.enter.exact.prevent="handleSend"
            />
            <el-button 
              type="primary" 
              :loading="loading"
              :disabled="!inputMessage.trim()"
              @click="handleSend"
            >
              发送
            </el-button>
          </div>
          <div class="input-tip">
            按 Enter 发送，Shift + Enter 换行
          </div>
        </el-footer>
      </el-container>
    </el-container>
  </div>
</template>

<script setup>
import { ref, computed, nextTick, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getDocument } from '@/api/documents'
import { chatWithDocument, getChatSessions, getChatHistory } from '@/api/ai'
import { useUserStore } from '@/stores/user'
import { ElMessage } from 'element-plus'
import { 
  ArrowLeft, User, Tools, ChatDotRound, Plus 
} from '@element-plus/icons-vue'
import { marked } from 'marked'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const document = ref(null)
const sessions = ref([])
const messages = ref([])
const currentSessionId = ref(null)
const inputMessage = ref('')
const loading = ref(false)
const messagesContainer = ref(null)

const docId = computed(() => route.params.id)

const freeCount = computed(() => {
  const used = userStore.profile?.daily_usage_count || 0
  return Math.max(0, 3 - used)
})

onMounted(() => {
  loadDocument()
  loadSessions()
})

async function loadDocument() {
  try {
    const data = await getDocument(docId.value)
    document.value = data
  } catch (e) {
    console.error('加载文档失败', e)
  }
}

async function loadSessions() {
  try {
    const data = await getChatSessions(docId.value)
    sessions.value = data
    if (data.length > 0 && !currentSessionId.value) {
      switchSession(data[0].session_id)
    }
  } catch (e) {
    console.error('加载会话列表失败', e)
  }
}

async function switchSession(sessionId) {
  currentSessionId.value = sessionId
  try {
    const data = await getChatHistory(sessionId, docId.value)
    messages.value = data
    nextTick(() => {
      scrollToBottom()
    })
  } catch (e) {
    console.error('加载聊天记录失败', e)
  }
}

function createNewChat() {
  currentSessionId.value = null
  messages.value = []
}

function formatMessage(content) {
  try {
    return marked(content)
  } catch (e) {
    return content.replace(/\n/g, '<br>')
  }
}

function formatDate(dateStr) {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  const now = new Date()
  const diff = now - date
  
  if (diff < 60000) return '刚刚'
  if (diff < 3600000) return Math.floor(diff / 60000) + '分钟前'
  if (diff < 86400000) return Math.floor(diff / 3600000) + '小时前'
  if (diff < 604800000) return Math.floor(diff / 86400000) + '天前'
  
  return date.toLocaleDateString('zh-CN')
}

function scrollToBottom() {
  if (messagesContainer.value) {
    messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
  }
}

async function handleSend() {
  const question = inputMessage.value.trim()
  if (!question || loading.value) return
  
  inputMessage.value = ''
  
  const userMsg = {
    id: Date.now(),
    role: 'user',
    content: question
  }
  messages.value.push(userMsg)
  
  nextTick(() => {
    scrollToBottom()
  })
  
  loading.value = true
  try {
    const data = await chatWithDocument({
      document_id: docId.value,
      session_id: currentSessionId.value || undefined,
      question: question
    })
    
    currentSessionId.value = data.session_id
    messages.value.push(data.message)
    userStore.fetchProfile()
    loadSessions()
    
    nextTick(() => {
      scrollToBottom()
    })
  } catch (e) {
    console.error('发送消息失败', e)
    ElMessage.error('发送失败，请重试')
  } finally {
    loading.value = false
  }
}

function goBack() {
  router.back()
}
</script>

<style scoped>
.chat-page {
  height: calc(100vh - 60px - 48px);
  margin: -24px;
}

.chat-container {
  height: 100%;
}

.chat-sidebar {
  background: #fff;
  border-right: 1px solid #e4e7ed;
  display: flex;
  flex-direction: column;
}

.sidebar-header {
  padding: 16px;
  border-bottom: 1px solid #e4e7ed;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.sidebar-title {
  font-size: 16px;
  font-weight: 500;
  margin: 0;
  color: #303133;
}

.session-list {
  flex: 1;
  overflow-y: auto;
  padding: 8px;
}

.session-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px;
  border-radius: 6px;
  cursor: pointer;
  margin-bottom: 4px;
  transition: background 0.2s;
}

.session-item:hover {
  background: #f5f7fa;
}

.session-item.active {
  background: #ecf5ff;
}

.session-info {
  flex: 1;
  min-width: 0;
}

.session-title {
  font-size: 14px;
  color: #303133;
  margin-bottom: 4px;
}

.session-time {
  font-size: 12px;
  color: #c0c4cc;
}

.chat-header {
  background: #fff;
  border-bottom: 1px solid #e4e7ed;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
  height: 56px;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

.doc-title {
  font-size: 16px;
  font-weight: 500;
  color: #303133;
}

.tip {
  font-size: 12px;
  color: #909399;
}

.chat-main {
  padding: 0;
  background: #f5f7fa;
  overflow: hidden;
}

.messages-container {
  height: 100%;
  overflow-y: auto;
  padding: 24px;
}

.message {
  display: flex;
  gap: 12px;
  margin-bottom: 20px;
}

.message.user {
  flex-direction: row-reverse;
}

.avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: #f0f2f5;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  font-size: 20px;
}

.message.user .avatar {
  background: #409EFF;
  color: #fff;
}

.message-content {
  max-width: 70%;
  min-width: 0;
  overflow: hidden;
}

.message-bubble {
  padding: 12px 16px;
  background: #fff;
  border-radius: 12px;
  font-size: 14px;
  line-height: 1.6;
  color: #303133;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05);
  word-wrap: break-word;
  word-break: break-word;
  overflow-wrap: break-word;
  overflow: hidden;
}

.message.user .message-bubble {
  background: #409EFF;
  color: #fff;
}

.message-bubble :deep(p) {
  margin: 8px 0;
}

.message-bubble :deep(p:first-child) {
  margin-top: 0;
}

.message-bubble :deep(p:last-child) {
  margin-bottom: 0;
}

.message-bubble :deep(ul),
.message-bubble :deep(ol) {
  padding-left: 20px;
  margin: 8px 0;
}

.message-bubble :deep(li) {
  margin: 4px 0;
}

.message-bubble :deep(pre) {
  background: #f5f7fa;
  border-radius: 6px;
  padding: 12px;
  margin: 8px 0;
  overflow-x: auto;
  font-size: 13px;
  line-height: 1.5;
}

.message-bubble :deep(code) {
  font-family: 'Menlo', 'Monaco', 'Courier New', monospace;
  font-size: 13px;
}

.message-bubble :deep(p code) {
  background: #f5f7fa;
  padding: 2px 6px;
  border-radius: 3px;
  color: #e6a23c;
}

.message-bubble :deep(pre code) {
  background: none;
  padding: 0;
  color: inherit;
}

.message-bubble :deep(blockquote) {
  border-left: 4px solid #dcdfe6;
  padding-left: 12px;
  margin: 8px 0;
  color: #909399;
}

.message-bubble :deep(table) {
  border-collapse: collapse;
  width: 100%;
  margin: 8px 0;
  font-size: 13px;
}

.message-bubble :deep(th),
.message-bubble :deep(td) {
  border: 1px solid #ebeef5;
  padding: 8px;
  text-align: left;
}

.message-bubble :deep(th) {
  background: #f5f7fa;
  font-weight: 600;
}

.message-bubble :deep(a) {
  color: #409EFF;
  text-decoration: none;
}

.message-bubble :deep(a:hover) {
  text-decoration: underline;
}

.message-bubble :deep(img) {
  max-width: 100%;
  height: auto;
  border-radius: 4px;
}

.message-bubble.typing {
  display: flex;
  gap: 4px;
  padding: 16px;
}

.message-bubble.typing span {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #c0c4cc;
  animation: typing 1.4s infinite ease-in-out;
}

.message-bubble.typing span:nth-child(2) {
  animation-delay: 0.2s;
}

.message-bubble.typing span:nth-child(3) {
  animation-delay: 0.4s;
}

@keyframes typing {
  0%, 60%, 100% {
    transform: translateY(0);
  }
  30% {
    transform: translateY(-6px);
  }
}

.welcome {
  text-align: center;
  padding: 60px 0;
  color: #909399;
}

.welcome h3 {
  font-size: 18px;
  margin: 16px 0 8px;
  color: #606266;
}

.welcome p {
  margin: 0;
  font-size: 14px;
}

.chat-footer {
  background: #fff;
  border-top: 1px solid #e4e7ed;
  padding: 16px 20px;
  height: auto;
}

.input-area {
  display: flex;
  gap: 12px;
  align-items: flex-end;
}

.input-area .el-textarea {
  flex: 1;
}

.input-tip {
  text-align: right;
  font-size: 12px;
  color: #c0c4cc;
  margin-top: 8px;
}
</style>
