<template>
  <div class="admin-layout">
    <admin-sidebar />
    <div class="admin-main">
      <admin-header title="知识库管理" />

      <div class="page-container">
        <div class="toolbar">
          <el-button type="primary" @click="showAddDialog = true">
            <el-icon><Plus /></el-icon> 新增文档
          </el-button>
          <el-upload
            :http-request="handleUpload"
            :show-file-list="false"
            accept=".txt,.pdf,.docx"
          >
            <el-button>
              <el-icon><Upload /></el-icon> 上传文件
            </el-button>
          </el-upload>
          <el-input
            v-model="searchQuery"
            placeholder="搜索知识库..."
            prefix-icon="Search"
            style="width: 300px; margin-left: auto;"
            @keyup.enter="handleSearch"
          />
        </div>

        <el-table :data="documents" stripe style="width: 100%">
          <el-table-column prop="title" label="文档标题" min-width="200" />
          <el-table-column prop="category" label="分类" width="120">
            <template #default="{ row }">
              <el-tag :type="categoryType(row.category)" size="small">
                {{ categoryLabel(row.category) }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="tags" label="标签" width="200">
            <template #default="{ row }">
              <el-tag v-for="tag in (row.tags || [])" :key="tag" size="small" style="margin: 2px">
                {{ tag }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="source" label="来源" width="150" />
          <el-table-column prop="created_at" label="创建时间" width="180" />
          <el-table-column label="操作" width="200" fixed="right">
            <template #default="{ row }">
              <el-button text type="primary" @click="viewDocument(row)">查看</el-button>
              <el-button text type="danger" @click="deleteDocument(row)">删除</el-button>
            </template>
          </el-table-column>
        </el-table>

        <el-empty v-if="documents.length === 0" description="暂无知识文档" />
      </div>
    </div>

    <!-- 新增文档对话框 -->
    <el-dialog v-model="showAddDialog" title="新增知识文档" width="700px">
      <el-form :model="docForm" label-width="80px">
        <el-form-item label="标题" required>
          <el-input v-model="docForm.title" />
        </el-form-item>
        <el-form-item label="分类">
          <el-select v-model="docForm.category">
            <el-option label="通用" value="general" />
            <el-option label="历史" value="history" />
            <el-option label="文化" value="culture" />
            <el-option label="景点" value="scenic" />
            <el-option label="常见问题" value="faq" />
          </el-select>
        </el-form-item>
        <el-form-item label="标签">
          <el-input v-model="tagInput" placeholder="输入标签后按回车" @keyup.enter="addTag" />
          <div class="tags">
            <el-tag
              v-for="(tag, index) in docForm.tags"
              :key="index"
              closable
              @close="removeTag(index)"
              style="margin: 2px"
            >
              {{ tag }}
            </el-tag>
          </div>
        </el-form-item>
        <el-form-item label="内容" required>
          <el-input v-model="docForm.content" type="textarea" :rows="12" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showAddDialog = false">取消</el-button>
        <el-button type="primary" @click="submitDocument" :loading="isSubmitting">
          提交
        </el-button>
      </template>
    </el-dialog>

    <!-- 查看文档对话框 -->
    <el-dialog v-model="showViewDialog" title="文档详情" width="700px">
      <h3>{{ viewDoc.title }}</h3>
      <div class="doc-meta">
        <el-tag size="small">{{ categoryLabel(viewDoc.category) }}</el-tag>
        <span class="doc-source">来源: {{ viewDoc.source }}</span>
      </div>
      <div class="doc-content">{{ viewDoc.content }}</div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { knowledgeApi } from '@/api'
import AdminSidebar from '@/components/admin/AdminSidebar.vue'
import AdminHeader from '@/components/admin/AdminHeader.vue'

const documents = ref<any[]>([])
const searchQuery = ref('')
const showAddDialog = ref(false)
const showViewDialog = ref(false)
const isSubmitting = ref(false)
const tagInput = ref('')
const viewDoc = ref<any>({})

const docForm = ref({
  title: '',
  content: '',
  category: 'general',
  tags: [] as string[]
})

const categoryType = (cat: string) => {
  const types: Record<string, string> = { history: 'warning', culture: 'success', scenic: 'primary', faq: 'info' }
  return types[cat] || ''
}

const categoryLabel = (cat: string) => {
  const labels: Record<string, string> = { general: '通用', history: '历史', culture: '文化', scenic: '景点', faq: '常见问题' }
  return labels[cat] || cat
}

const addTag = () => {
  if (tagInput.value.trim() && !docForm.value.tags.includes(tagInput.value.trim())) {
    docForm.value.tags.push(tagInput.value.trim())
  }
  tagInput.value = ''
}

const removeTag = (index: number) => {
  docForm.value.tags.splice(index, 1)
}

const loadDocuments = async () => {
  try {
    const res: any = await knowledgeApi.getDocuments()
    documents.value = res.documents || []
  } catch (error) {
    console.error('加载文档失败:', error)
  }
}

const submitDocument = async () => {
  if (!docForm.value.title || !docForm.value.content) {
    ElMessage.warning('请填写标题和内容')
    return
  }

  isSubmitting.value = true
  try {
    await knowledgeApi.addDocument(docForm.value)
    ElMessage.success('文档添加成功')
    showAddDialog.value = false
    docForm.value = { title: '', content: '', category: 'general', tags: [] }
    await loadDocuments()
  } catch (error) {
    ElMessage.error('添加文档失败')
  } finally {
    isSubmitting.value = false
  }
}

const handleUpload = async (options: any) => {
  try {
    await knowledgeApi.uploadDocument(options.file, 'general')
    ElMessage.success('文件上传成功')
    await loadDocuments()
  } catch (error) {
    ElMessage.error('上传失败')
  }
}

const viewDocument = async (row: any) => {
  try {
    const res: any = await knowledgeApi.getDocumentDetail(row.id)
    viewDoc.value = res
    showViewDialog.value = true
  } catch (error) {
    ElMessage.error('获取文档详情失败')
  }
}

const deleteDocument = async (row: any) => {
  try {
    await ElMessageBox.confirm('确定删除该文档吗？', '提示')
    await knowledgeApi.deleteDocument(row.id)
    ElMessage.success('删除成功')
    await loadDocuments()
  } catch {
    // 取消删除
  }
}

const handleSearch = async () => {
  if (!searchQuery.value.trim()) {
    await loadDocuments()
    return
  }
  try {
    const res: any = await knowledgeApi.search(searchQuery.value)
    documents.value = (res.results || []).map((r: any) => ({
      title: r.content.slice(0, 50),
      content: r.content,
      category: 'general',
      tags: [],
      source: '',
      score: r.score
    }))
  } catch (error) {
    console.error('搜索失败:', error)
  }
}

onMounted(loadDocuments)
</script>

<style scoped lang="scss">
.admin-layout {
  display: flex;
  height: 100vh;
}

.admin-main {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.toolbar {
  display: flex;
  gap: 10px;
  margin-bottom: 20px;
  align-items: center;
}

.doc-meta {
  display: flex;
  gap: 10px;
  align-items: center;
  margin: 10px 0;

  .doc-source {
    font-size: 13px;
    color: #909399;
  }
}

.doc-content {
  white-space: pre-wrap;
  font-size: 14px;
  line-height: 1.8;
  color: #606266;
  max-height: 400px;
  overflow-y: auto;
  padding: 15px;
  background: #fafafa;
  border-radius: 8px;
}

.tags {
  display: flex;
  flex-wrap: wrap;
  margin-top: 5px;
}
</style>
