<template>
  <div class="student-manage-page">
    <el-card class="page-card">
      <template #header>
        <div class="card-header">
          <span>学生管理</span>
          <el-button type="primary" @click="resetForm">
            <el-icon><Plus /></el-icon>
            新增学生
          </el-button>
        </div>
      </template>

      <!-- 学生列表 -->
      <el-table :data="studentList" style="margin-bottom: 20px" v-loading="loading">
        <el-table-column prop="student_id" label="ID" width="80" />
        <el-table-column prop="name" label="姓名" />
        <el-table-column prop="student_no" label="学号" />
        <el-table-column prop="grade" label="年级" />
        <el-table-column prop="class_name" label="班级" />
        <el-table-column label="操作" width="150">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click="form = { ...row }; isEditing = true">
              编辑
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-divider />

      <!-- 学生表单 -->
      <h3>{{ isEditing ? '编辑学生' : '新增学生' }}</h3>
      <el-form :model="form" label-width="100px" class="student-form">
        <el-row :gutter="20">
          <el-col :xs="24" :sm="12" :md="8">
            <el-form-item label="学生ID" v-if="isEditing">
              <el-input v-model="form.student_id" disabled />
            </el-form-item>
          </el-col>
          <el-col :xs="24" :sm="12" :md="8">
            <el-form-item label="姓名" required>
              <el-input
                v-model="form.name"
                placeholder="请输入学生姓名"
              />
            </el-form-item>
          </el-col>
          <el-col :xs="24" :sm="12" :md="8">
            <el-form-item label="学号">
              <el-input
                v-model="form.student_no"
                placeholder="请输入学号"
              />
            </el-form-item>
          </el-col>
          <el-col :xs="24" :sm="12" :md="8">
            <el-form-item label="年级">
              <el-input
                v-model="form.grade"
                placeholder="如：高一、二年级"
              />
            </el-form-item>
          </el-col>
          <el-col :xs="24" :sm="12" :md="8">
            <el-form-item label="班级">
              <el-input
                v-model="form.class_name"
                placeholder="如：1班、2班"
              />
            </el-form-item>
          </el-col>
          <el-col :xs="24" :sm="12" :md="8">
            <el-form-item>
              <el-button type="success" :loading="saving" @click="saveStudent">
                {{ isEditing ? '更新' : '创建' }}
              </el-button>
              <el-button @click="resetForm">重置</el-button>
            </el-form-item>
          </el-col>
        </el-row>
      </el-form>

      <el-alert
        title="说明"
        type="info"
        :closable="false"
        show-icon
        class="help-text"
      >
        <p>1. 一个登录账号可以管理多个学生（如家长管理多个孩子）</p>
        <p>2. 点击"新增学生"创建新学生，点击列表中的"编辑"修改已有学生</p>
      </el-alert>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import { getStudentById, createStudent, updateStudent, getStudentsByUser } from '@/api/student'

const form = ref({
  student_id: null,
  user_id: null,
  name: '',
  student_no: '',
  grade: '',
  class_name: ''
})

// 学生列表
const studentList = ref([])
const isEditing = ref(false)

const loading = ref(false)
const saving = ref(false)

// 加载当前用户的学生列表
const loadStudents = async () => {
  const userId = localStorage.getItem('userId')
  if (!userId) {
    ElMessage.warning('请先登录')
    return
  }
  loading.value = true
  try {
    const res = await getStudentsByUser(userId)
    studentList.value = res || []
  } catch (error) {
    console.error('加载学生列表失败:', error)
  } finally {
    loading.value = false
  }
}

const fetchStudent = async () => {
  if (!form.value.student_id) {
    ElMessage.warning('请输入学生ID')
    return
  }
  loading.value = true
  try {
    const res = await getStudentById(form.value.student_id)
    if (res) {
      form.value = { ...res }
      isEditing.value = true
    } else {
      ElMessage.info('未找到该学生')
      isEditing.value = false
    }
  } catch (error) {
    console.error('查询学生失败:', error)
    isEditing.value = false
  } finally {
    loading.value = false
  }
}

const saveStudent = async () => {
  const name = (form.value.name || '').trim()
  if (!name) {
    ElMessage.warning('请填写学生姓名')
    return
  }
  
  const userId = localStorage.getItem('userId')
  if (!userId) {
    ElMessage.warning('请先登录')
    return
  }
  
  saving.value = true
  try {
    if (isEditing.value && form.value.student_id) {
      // 更新
      await updateStudent(form.value.student_id, {
        name,
        student_no: form.value.student_no,
        grade: form.value.grade,
        class_name: form.value.class_name
      })
      ElMessage.success('更新成功')
    } else {
      // 创建
      await createStudent({
        user_id: parseInt(userId),
        name,
        student_no: form.value.student_no,
        grade: form.value.grade,
        class_name: form.value.class_name
      })
      ElMessage.success('创建成功')
    }
    loadStudents()
  } catch (error) {
    console.error('保存学生失败:', error)
  } finally {
    saving.value = false
  }
}

const resetForm = () => {
  form.value = {
    student_id: null,
    user_id: null,
    name: '',
    student_no: '',
    grade: '',
    class_name: ''
  }
  isEditing.value = false
}

onMounted(() => {
  loadStudents()
})
</script>

<style lang="scss" scoped>
.student-manage-page {
  max-width: 1400px;
  margin: 0 auto;
}

.student-form {
  padding: 20px;
  background: #f5f7fa;
  border-radius: 4px;
}

.help-text {
  margin-top: 20px;
}
</style>
