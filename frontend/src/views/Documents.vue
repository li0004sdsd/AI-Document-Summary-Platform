<template>
  <div class="documents-page">
    <div class="page-header">
      <div class="header-left">
        <h2 class="page-title">我的文档</h2>
        <span class="doc-count">共 {{ total }} 个文档</span>
      </div>
      <div class="header-right">
        <el-input
          v-model="searchKeyword"
          placeholder="搜索文档..."
          :prefix-icon="Search"
          clearable
          style="width: 250px; margin-right: 12px;"
          @keyup.enter="handleSearch"
          @clear="handleSearch"
        />
        <el-button type="primary" @click="goToUpload">
          <el-icon><Upload /></el-icon>
          上传文档
        </el-button>
      </div>
    </div>
    
    <div v-loading="loading" class="document-list">
      <el-empty v-if="!loading && documents.length === 0" description="暂无文档，快去上传吧">
        <el-button type="primary" @click="goToUpload">上传文档</el-button>
      </el-empty>
      
      <el-row :gutter="20" v-else>
        <el-col :span="8" v-for="doc in documents" :key="doc.id">
          <el-card class="doc-card" shadow="hover" @click="goToDetail(doc.id)">
            <div class="doc-icon">
              <el-icon :size="48" color="#409EFF"><Document /></el-icon>
            </div>
            <div class="doc-info">
              <div class="doc-title text-ellipsis" :title="doc.title">{{ doc.title }}</div>
              <div class="doc-meta">
                <span>{{ doc.file_size_display }}</span>
                <span class="dot">·</span>
                <span>{{ doc.page_count }} 页</span>
              </div>
              <div class="doc-status">
                <el-tag :type="getStatusType(doc.status)" size="small">
                  {{ getStatusText(doc.status) }}
                </el-tag>
                <span class="doc-time">{{ formatDate(doc.created_at) }}</span>
              </div>
            </div>
            <div class="doc-actions" @click.stop>
              <el-button-group>
                <el-button size="small" @click.stop="goToSummarize(doc.id)" :disabled="doc.status !== 'parsed'">
                  <el-icon><MagicStick /></el-icon>
                  总结
                </el-button>
                <el-button size="small" @click.stop="goToChat(doc.id)" :disabled="doc.status !== 'parsed'">
                  <el-icon><ChatDotRound /></el-icon>
                  问答
                </el-button>
              </el-button-group>
              <el-dropdown @command="(cmd) => handleCommand(cmd, doc)">
                <el-button size="small">
                  <el-icon><MoreFilled /></el-icon>
                </el-button>
                <template #dropdown>
                  <el-dropdown-menu>
                    <el-dropdown-item command="detail">查看详情</el-dropdown-item>
                    <el-dropdown-item command="reparse" :disabled="doc.status === 'parsing'">重新解析</el-dropdown-item>
                    <el-dropdown-item command="delete" divided>删除</el-dropdown-item>
                  </el-dropdown-menu>
                </template>
              </el-dropdown>
            </div>
          </el-card>
        </el-col>
      </el-row>
      
      <div class="pagination" v-if="total > 0">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :total="total"
          :page-sizes="[10, 20, 50]"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="loadDocuments"
          @current-change="loadDocuments"
        />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getDocuments, searchDocuments, deleteDocument, reparseDocument } from '@/api/documents'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Upload, Document, MagicStick, ChatDotRound, MoreFilled } from '@element-plus/icons-vue'

const router = useRouter()

const documents = ref([])
const loading = ref(false)
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(12)
const searchKeyword = ref('')

onMounted(() => {
  loadDocuments()
})

async function loadDocuments() {
  loading.value = true
  try {
    if (searchKeyword.value) {
      const data = await searchDocuments(searchKeyword.value)
      documents.value = data.results || data
      total.value = data.count || data.length
    } else {
      const data = await getDocuments({ page: currentPage.value, page_size: pageSize.value })
      documents.value = data.results || data
      total.value = data.count || data.length
    }
  } catch (e) {
    console.error('加载文档失败', e)
  } finally {
    loading.value = false
  }
}

function handleSearch() {
  currentPage.value = 1
  loadDocuments()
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
  return date.toLocaleDateString('zh-CN')
}

function goToUpload() {
  router.push('/upload')
}

function goToDetail(id) {
  router.push(`/document/${id}`)
}

function goToSummarize(id) {
  router.push(`/summarize/${id}`)
}

function goToChat(id) {
  router.push(`/chat/${id}`)
}

async function handleCommand(command, doc) {
  if (command === 'detail') {
    goToDetail(doc.id)
  } else if (command === 'reparse') {
    try {
      await reparseDocument(doc.id)
      ElMessage.success('重新解析中')
      loadDocuments()
    } catch (e) {
      console.error('重新解析失败', e)
    }
  } else if (command === 'delete') {
    try {
      await ElMessageBox.confirm('确定要删除这个文档吗？', '提示', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      })
      await deleteDocument(doc.id)
      ElMessage.success('删除成功')
      loadDocuments()
    } catch (e) {
      if (e !== 'cancel') {
        console.error('删除失败', e)
      }
    }
  }
}
</script>

<style scoped>
.documents-page {
  padding: 0;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 16px;
}

.page-title {
  font-size: 24px;
  font-weight: 600;
  margin: 0;
  color: #303133;
}

.doc-count {
  color: #909399;
  font-size: 14px;
}

.header-right {
  display: flex;
  align-items: center;
}

.document-list {
  min-height: 300px;
}

.doc-card {
  cursor: pointer;
  margin-bottom: 20px;
  transition: all 0.3s;
}

.doc-card:hover {
  transform: translateY(-2px);
}

.doc-icon {
  text-align: center;
  padding: 20px 0;
  background: #ecf5ff;
  border-radius: 4px;
  margin-bottom: 16px;
}

.doc-info {
  margin-bottom: 16px;
}

.doc-title {
  font-size: 16px;
  font-weight: 500;
  color: #303133;
  margin-bottom: 8px;
}

.doc-meta {
  font-size: 13px;
  color: #909399;
  margin-bottom: 10px;
}

.doc-meta .dot {
  margin: 0 6px;
}

.doc-status {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 12px;
  color: #c0c4cc;
}

.doc-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 12px;
  border-top: 1px solid #ebeef5;
}

.pagination {
  display: flex;
  justify-content: center;
  margin-top: 24px;
}
</style>
