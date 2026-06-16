<template>
  <div class="upload-page">
    <h2 class="page-title">上传文档</h2>
    
    <el-card class="upload-card card-shadow">
      <el-upload
      class="upload-dragger"
      drag
      :auto-upload="false"
      :show-file-list="true"
      :limit="1"
      accept=".pdf"
      :on-change="handleFileChange"
      :on-exceed="handleExceed"
      :file-list="fileList"
    >
      <el-icon class="el-icon--upload"><UploadFilled /></el-icon>
      <div class="el-upload__text">
        将PDF文件拖到此处，或<em>点击上传</em>
      </div>
      <template #tip>
        <div class="el-upload__tip">
          支持 PDF 格式，单个文件不超过 50MB
        </div>
      </template>
    </el-upload>
    
    <div class="upload-form" v-if="fileList.length > 0">
      <el-form :model="form" label-width="100px">
        <el-form-item label="文档标题">
          <el-input v-model="form.title" placeholder="请输入文档标题" maxlength="默认使用文件名" />
        </el-form-item>
      </el-form>
      
      <div class="upload-actions">
        <el-button @click="handleReset">重新选择</el-button>
        <el-button type="primary" :loading="uploading" @click="handleUpload">
          开始上传
        </el-button>
      </div>
    </div>
    </el-card>
    
    <el-card class="tips-card card-shadow" style="margin-top: 24px;">
      <h3 class="tips-title">
        <el-icon color="#409EFF"><InfoFilled /></el-icon>
        上传说明
      </h3>
      <ul class="tips-list">
        <li>支持 PDF 格式文档</li>
        <li>单个文件大小不超过 50MB</li>
        <li>上传后系统将自动解析文档内容</li>
        <li>解析完成后可进行AI总结和文档问答</li>
        <li>免费用户每日可使用3次AI功能，升级会员无限制</li>
      </ul>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { uploadDocument } from '@/api/documents'
import { ElMessage } from 'element-plus'
import { UploadFilled, InfoFilled } from '@element-plus/icons-vue'

const router = useRouter()

const fileList = ref([])
const uploading = ref(false)

const form = reactive({
  title: ''
})

function handleFileChange(file, uploadFiles) {
  fileList.value = uploadFiles
  if (file.raw && !form.title) {
    form.title = file.name.replace('.pdf', '')
  }
}

function handleExceed() {
  ElMessage.warning('只能上传一个文件')
}

function handleReset() {
  fileList.value = []
  form.title = ''
}

async function handleUpload() {
  if (fileList.value.length === 0) {
    ElMessage.warning('请选择要上传的文件')
    return
  }
  
  const file = fileList.value[0].raw
  
  const formData = new FormData()
  formData.append('file', file)
  if (form.title) {
    formData.append('title', form.title)
  }
  
  uploading.value = true
  try {
    const data = await uploadDocument(formData)
    ElMessage.success('上传成功')
    router.push(`/document/${data.id}`)
  } catch (e) {
    console.error('上传失败', e)
  } finally {
    uploading.value = false
  }
}
</script>

<style scoped>
.upload-page {
  max-width: 700px;
  margin: 0 auto;
}

.page-title {
  font-size: 24px;
  font-weight: 600;
  margin-bottom: 24px;
  color: #303133;
}

.upload-card {
  padding: 20px;
}

.upload-dragger :deep(.el-upload-dragger) {
  padding: 40px 20px;
}

.upload-form {
  margin-top: 24px;
  padding-top: 24px;
  border-top: 1px solid #ebeef5;
}

.upload-actions {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  margin-top: 24px;
}

.tips-card {
  padding: 20px;
}

.tips-title {
  font-size: 16px;
  font-weight: 500;
  margin: 0 0 16px 0;
  display: flex;
  align-items: center;
  gap: 8px;
  color: #303133;
}

.tips-list {
  margin: 0;
  padding-left: 20px;
  color: #606266;
  line-height: 2;
  font-size: 14px;
}
</style>
