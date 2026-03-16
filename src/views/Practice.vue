<template>
  <div class="practice-page">
    <el-card class="page-card">
      <template #header>
        <span>训练推荐</span>
      </template>

      <div class="recommend-form">
        <el-form :model="recommendForm" :inline="false" label-width="100px">
          <el-row :gutter="20">
            <el-col :xs="24" :sm="12" :md="8">
              <el-form-item label="错题ID" required>
                <el-input-number
                  v-model="recommendForm.mistake_id"
                  :min="1"
                  placeholder="请输入错题ID"
                  style="width: 100%"
                />
              </el-form-item>
        </el-col>
        <el-col :xs="24" :sm="12" :md="8">
          <el-form-item label="学生ID" required>
            <el-input-number
              v-model="recommendForm.student_id"
              :min="1"
              placeholder="请输入学生ID"
              style="width: 100%"
            />
          </el-form-item>
        </el-col>
        <el-col :xs="24" :sm="12" :md="8">
          <el-form-item label="推荐数量">
            <el-input-number
              v-model="recommendForm.limit"
              :min="1"
              :max="20"
              placeholder="推荐题目数量"
              style="width: 100%"
            />
          </el-form-item>
        </el-col>
        <el-col :xs="24" :sm="12" :md="8">
          <el-form-item>
            <el-button type="primary" @click="getRecommendations" :loading="loading">
              获取推荐
            </el-button>
            <el-button @click="viewMistakeList">查看错题列表</el-button>
          </el-form-item>
        </el-col>
      </el-row>
        </el-form>
      </div>

      <el-divider />

      <div v-if="recommendations.length > 0" class="recommendations">
        <div class="recommendations-header">
          <h3>推荐题目（共 {{ recommendations.length }} 道）</h3>
          <el-button type="danger" link @click="clearRecommendations">
            <el-icon><Delete /></el-icon> 清空记录
          </el-button>
        </div>
        <el-row :gutter="20">
          <el-col
            v-for="(practice, index) in recommendations"
            :key="practice.id"
            :xs="24"
            :sm="12"
            :md="8"
            style="margin-bottom: 20px"
          >
            <el-card shadow="hover" class="practice-card">
              <template #header>
                <div class="card-header">
                  <span>题目 {{ index + 1 }}</span>
                  <el-tag :type="getDifficultyType(practice.difficulty)">
                    {{ getDifficultyText(practice.difficulty) }}
                  </el-tag>
                </div>
              </template>
              <div class="practice-content">
                <p class="question-text">{{ practice.question }}</p>
                <div class="practice-meta">
                  <el-tag size="small" type="info">
                    {{ practice.knowledge_point || '未知知识点' }}
                  </el-tag>
                </div>
              </div>
            </el-card>
          </el-col>
        </el-row>
      </div>

      <el-empty v-else-if="!loading" description="暂无推荐题目，请填写信息后点击'获取推荐'" />
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Delete } from '@element-plus/icons-vue'
import { recommendPractice } from '@/api/practice'

const route = useRoute()
const router = useRouter()

const loading = ref(false)
const recommendForm = ref({
  mistake_id: null,
  student_id: 1,
  limit: 3
})
const recommendations = ref([])

// 从 localStorage 恢复数据
const savedRecommendations = localStorage.getItem('practice_recommendations')
const savedForm = localStorage.getItem('practice_form')
if (savedRecommendations) {
  recommendations.value = JSON.parse(savedRecommendations)
}
if (savedForm) {
  const parsed = JSON.parse(savedForm)
  recommendForm.value = { ...recommendForm.value, ...parsed }
}

// 持久化到 localStorage
watch(recommendations, (val) => {
  localStorage.setItem('practice_recommendations', JSON.stringify(val))
}, { deep: true })

watch(recommendForm, (val) => {
  localStorage.setItem('practice_form', JSON.stringify(val))
}, { deep: true })

const getRecommendations = async () => {
  if (!recommendForm.value.mistake_id || !recommendForm.value.student_id) {
    return
  }
  
  loading.value = true
  try {
    const res = await recommendPractice(recommendForm.value.mistake_id, {
      student_id: recommendForm.value.student_id,
      limit: recommendForm.value.limit
    })
    recommendations.value = res || []
  } catch (error) {
    console.error('获取推荐失败:', error)
  } finally {
    loading.value = false
  }
}

const viewMistakeList = () => {
  router.push('/mistakes')
}

const clearRecommendations = () => {
  recommendations.value = []
  localStorage.removeItem('practice_recommendations')
  localStorage.removeItem('practice_form')
  ElMessage.success('已清空推荐记录')
}

const getDifficultyType = (difficulty) => {
  const map = {
    easy: 'success',
    medium: 'warning',
    hard: 'danger'
  }
  return map[difficulty] || 'info'
}

const getDifficultyText = (difficulty) => {
  const map = {
    easy: '简单',
    medium: '中等',
    hard: '困难'
  }
  return map[difficulty] || difficulty
}

onMounted(() => {
  // 如果URL中有错题ID参数，自动填充
  if (route.query.mistake_id) {
    recommendForm.value.mistake_id = parseInt(route.query.mistake_id)
    getRecommendations()
  }
})
</script>

<style lang="scss" scoped>
.practice-page {
  max-width: 1400px;
  margin: 0 auto;
  
  .recommend-form {
    padding: 20px;
    background: #f5f7fa;
    border-radius: 4px;
  }
  
  .recommendations {
    .recommendations-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 20px;
      
      h3 {
        margin: 0;
      }
    }
    
    .practice-card {
      height: 100%;
      
      .card-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
      }
      
      .practice-content {
        .question-text {
          margin: 0 0 15px 0;
          padding: 15px;
          background: #f5f7fa;
          border-radius: 4px;
          white-space: pre-wrap;
          line-height: 1.6;
          min-height: 80px;
        }
        
        .practice-meta {
          display: flex;
          gap: 10px;
        }
      }
    }
  }
}
</style>

