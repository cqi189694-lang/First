<template>
  <div class="mistake-list">
    <el-card class="page-card">
      <template #header>
        <div class="card-header">
          <span>错题管理</span>
          <el-button type="primary" @click="showCreateDialog = true">
            <el-icon><Plus /></el-icon>
            添加错题
          </el-button>
        </div>
      </template>

      <!-- 搜索和筛选 -->
      <div class="filter-section">
        <el-row :gutter="20">
          <el-col :xs="24" :sm="12" :md="6">
            <el-input
              v-model="filters.search"
              placeholder="搜索关键词"
              clearable
              @clear="loadMistakes"
              @keyup.enter="loadMistakes"
            >
              <template #prefix>
                <el-icon><Search /></el-icon>
              </template>
            </el-input>
          </el-col>
          <el-col :xs="24" :sm="12" :md="5">
            <el-input
              v-model="filters.knowledge_point"
              placeholder="知识点"
              clearable
              @clear="loadMistakes"
            />
          </el-col>
          <el-col :xs="24" :sm="12" :md="5">
            <el-input
              v-model="filters.error_type"
              placeholder="错误类型"
              clearable
              @clear="loadMistakes"
            />
          </el-col>
          <el-col :xs="24" :sm="12" :md="4">
            <el-select
              v-model="filters.has_analysis"
              placeholder="分析状态"
              clearable
              @change="loadMistakes"
            >
              <el-option label="已分析" :value="true" />
              <el-option label="未分析" :value="false" />
            </el-select>
          </el-col>
          <el-col :xs="24" :sm="12" :md="4">
            <el-button type="primary" @click="loadMistakes">搜索</el-button>
            <el-button @click="resetFilters">重置</el-button>
          </el-col>
        </el-row>
      </div>

      <!-- 错题列表 -->
      <el-skeleton :rows="10" animated v-if="loading && mistakeList.length === 0">
        <template #template>
          <div class="skeleton-row">
            <el-skeleton-item variant="text" style="width: 60px; margin-right: 10px" />
            <el-skeleton-item variant="text" style="width: 300px; margin-right: 10px" />
            <el-skeleton-item variant="text" style="width: 200px; margin-right: 10px" />
            <el-skeleton-item variant="text" style="width: 150px; margin-right: 10px" />
            <el-skeleton-item variant="text" style="width: 120px; margin-right: 10px" />
            <el-skeleton-item variant="text" style="width: 100px; margin-right: 10px" />
            <el-skeleton-item variant="text" style="width: 100px; margin-right: 10px" />
            <el-skeleton-item variant="button" style="width: 60px; margin-right: 10px" />
            <el-skeleton-item variant="button" style="width: 60px" />
          </div>
        </template>
      </el-skeleton>
      <div class="table-wrapper" v-else>
        <el-table :data="mistakeList" v-loading="false" stripe>
          <el-table-column prop="id" label="ID" width="80" fixed="left" />
          <el-table-column prop="question" label="题目" min-width="300" show-overflow-tooltip />
          <el-table-column prop="student_answer" label="学生答案" width="200" show-overflow-tooltip />
          <el-table-column prop="knowledge_point" label="知识点" width="150" show-overflow-tooltip />
          <el-table-column prop="error_type" label="错误类型" width="120" />
          <el-table-column label="分析状态" width="100">
            <template #default="{ row }">
              <el-tag :type="row.analysis ? 'success' : 'info'">
                {{ row.analysis ? '已分析' : '未分析' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="置信度" width="100">
            <template #default="{ row }">
              <span v-if="row.confidence">
                {{ (row.confidence * 100).toFixed(1) }}%
              </span>
              <span v-else>-</span>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="200" fixed="right">
            <template #default="{ row }">
              <el-button link type="primary" @click="viewDetail(row.id)">详情</el-button>
              <el-button link type="success" @click="analyze(row.id)" :disabled="analyzingId === row.id">
                {{ analyzingId === row.id ? '分析中...' : '分析' }}
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>

      <!-- 分页 -->
      <div class="pagination">
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.pageSize"
          :total="pagination.total"
          :page-sizes="[10, 20, 50, 100]"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="loadMistakes"
          @current-change="loadMistakes"
        />
      </div>
    </el-card>

    <!-- 创建错题对话框 -->
    <el-dialog v-model="showCreateDialog" title="添加错题" width="600px">
      <el-form :model="newMistake" label-width="100px">
        <el-form-item label="选择学生" required>
          <el-select v-model="selectedStudentId" placeholder="请选择学生" style="width: 100%">
            <el-option
              v-for="student in studentList"
              :key="student.student_id"
              :label="student.name"
              :value="student.student_id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="题目内容" required>
          <el-input
            v-model="newMistake.question"
            type="textarea"
            :rows="3"
            placeholder="请输入题目内容"
          />
        </el-form-item>
        <el-form-item label="正确答案" required>
          <el-input
            v-model="newMistake.correct_answer"
            placeholder="请输入正确答案"
          />
        </el-form-item>
        <el-form-item label="学生答案" required>
          <el-input
            v-model="newMistake.student_answer"
            placeholder="请输入学生答案"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreateDialog = false">取消</el-button>
        <el-button type="primary" @click="handleCreate" :loading="creating">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Plus, Search } from '@element-plus/icons-vue'
import { createMistake, getMistakeList } from '@/api/mistake'
import { analyzeMistake } from '@/api/analyze'
import { getStudentsByUser } from '@/api/student'

const router = useRouter()

const loading = ref(false)
const creating = ref(false)
const mistakeList = ref([])
const showCreateDialog = ref(false)
const analyzingId = ref(null)

const filters = ref({
  search: '',
  knowledge_point: '',
  error_type: '',
  has_analysis: null
})

const pagination = ref({
  page: 1,
  pageSize: 10,
  total: 0
})

const newMistake = ref({
  question: '',
  correct_answer: '',
  student_answer: ''
})

// 学生选择相关
const studentList = ref([])
const selectedStudentId = ref(null)

// 加载学生列表
const loadStudents = async () => {
  try {
    // 从本地存储获取当前用户ID
    const userId = localStorage.getItem('userId')
    if (userId) {
      const res = await getStudentsByUser(userId)
      studentList.value = res || []
      // 默认选择第一个学生
      if (studentList.value.length > 0 && !selectedStudentId.value) {
        selectedStudentId.value = studentList.value[0].student_id
      }
    }
  } catch (error) {
    console.error('加载学生列表失败:', error)
  }
}

const loadMistakes = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.value.page,
      page_size: pagination.value.pageSize,
      ...filters.value
    }
    // 移除空值
    Object.keys(params).forEach(key => {
      if (params[key] === '' || params[key] === null) {
        delete params[key]
      }
    })
    
    const res = await getMistakeList(params)
    mistakeList.value = res.items || []
    pagination.value.total = res.total || 0
  } catch (error) {
    console.error('加载错题列表失败:', error)
  } finally {
    loading.value = false
  }
}

const resetFilters = () => {
  filters.value = {
    search: '',
    knowledge_point: '',
    error_type: '',
    has_analysis: null
  }
  pagination.value.page = 1
  loadMistakes()
}

const handleCreate = async () => {
  if (!newMistake.value.question || !newMistake.value.correct_answer || !newMistake.value.student_answer) {
    ElMessage.warning('请填写完整信息')
    return
  }
  if (!selectedStudentId.value) {
    ElMessage.warning('请选择学生')
    return
  }
  
  creating.value = true
  try {
    await createMistake(newMistake.value, selectedStudentId.value)
    ElMessage.success('添加成功')
    showCreateDialog.value = false
    newMistake.value = {
      question: '',
      correct_answer: '',
      student_answer: ''
    }
    loadMistakes()
  } catch (error) {
    console.error('创建错题失败:', error)
  } finally {
    creating.value = false
  }
}

const viewDetail = (id) => {
  router.push(`/mistakes/${id}`)
}

const analyze = async (id) => {
  analyzingId.value = id
  try {
    await analyzeMistake(id)
    ElMessage.success('分析完成')
    loadMistakes()
  } catch (error) {
    console.error('分析失败:', error)
  } finally {
    analyzingId.value = null
  }
}

onMounted(() => {
  loadMistakes()
  loadStudents()
})
</script>

<style lang="scss" scoped>
.mistake-list {
  max-width: 1400px;
  margin: 0 auto;
  
  .page-card {
    min-height: calc(100vh - 120px);
  }
  
  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 18px;
    font-weight: bold;
  }
  
  .filter-section {
    margin-bottom: 20px;
    padding: 20px;
    background: #f5f7fa;
    border-radius: 4px;
  }
  
  // 骨架屏样式
  .skeleton-row {
    display: flex;
    align-items: center;
    padding: 12px 0;
    border-bottom: 1px solid #f0f0f0;
  }
  
  .table-wrapper {
    overflow-x: auto;
    margin-bottom: 20px;
    
    @media (max-width: 768px) {
      font-size: 12px;
    }
  }
  
  .pagination {
    margin-top: 20px;
    display: flex;
    justify-content: flex-end;
    
    @media (max-width: 768px) {
      justify-content: center;
    }
  }
}
</style>

