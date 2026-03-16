<template>
  <div class="profile-page">
    <el-card class="page-card">
      <template #header>
        <div class="header-with-stats">
          <span>学生画像</span>
          <el-button type="primary" size="small" @click="showStatsDialog">
            查看整体统计
          </el-button>
        </div>
      </template>

      <!-- 整体统计卡片 -->
      <div v-if="overallStats.total_knowledge_points > 0" class="stats-overview">
        <el-row :gutter="20">
          <el-col :xs="12" :sm="8" :md="4">
            <div class="stat-card">
              <div class="stat-value">{{ overallStats.total_knowledge_points }}</div>
              <div class="stat-label">知识点总数</div>
            </div>
          </el-col>
          <el-col :xs="12" :sm="8" :md="4">
            <div class="stat-card">
              <div class="stat-value">{{ overallStats.average_mastery }}%</div>
              <div class="stat-label">平均掌握度</div>
            </div>
          </el-col>
          <el-col :xs="12" :sm="8" :md="4">
            <div class="stat-card">
              <div class="stat-value">{{ overallStats.total_practices }}</div>
              <div class="stat-label">总练习次数</div>
            </div>
          </el-col>
          <el-col :xs="12" :sm="8" :md="4">
            <div class="stat-card">
              <div class="stat-value">{{ overallStats.overall_accuracy }}%</div>
              <div class="stat-label">整体正确率</div>
            </div>
          </el-col>
          <el-col :xs="12" :sm="8" :md="4">
            <div class="stat-card">
              <div class="stat-value" style="color: #67c23a">{{ overallStats.mastered_count }}</div>
              <div class="stat-label">已掌握</div>
            </div>
          </el-col>
          <el-col :xs="12" :sm="8" :md="4">
            <div class="stat-card">
              <div class="stat-value" style="color: #f56c6c">{{ overallStats.weak_count }}</div>
              <div class="stat-label">薄弱点</div>
            </div>
          </el-col>
        </el-row>
      </div>

      <div class="search-section">
        <el-form :inline="false" :model="searchForm" label-width="80px">
          <el-row :gutter="20">
            <el-col :xs="24" :sm="12" :md="8">
              <el-form-item label="学生ID" required>
                <el-input-number
                  v-model="searchForm.student_id"
                  :min="1"
                  placeholder="请输入学生ID"
                  style="width: 100%"
                />
              </el-form-item>
            </el-col>
            <el-col :xs="24" :sm="12" :md="12">
              <el-form-item label="知识点">
                <el-input
                  v-model="searchForm.knowledge_point"
                  placeholder="筛选知识点（可选）"
                  clearable
                  style="width: 100%"
                />
              </el-form-item>
            </el-col>
            <el-col :xs="24" :sm="12" :md="4">
              <el-form-item>
                <el-button type="primary" @click="loadProfiles" :loading="loading">
                  查询
                </el-button>
                <el-button @click="resetSearch">重置</el-button>
              </el-form-item>
            </el-col>
          </el-row>
        </el-form>
      </div>

      <el-divider />

      <el-card shadow="hover" style="margin-bottom: 20px">
        <template #header>
          <span>更新掌握度</span>
        </template>
        <el-form :inline="false" :model="updateForm" label-width="100px">
          <el-row :gutter="20">
            <el-col :xs="24" :sm="12" :md="5">
              <el-form-item label="学生ID" required>
                <el-input-number v-model="updateForm.student_id" :min="1" style="width: 100%" />
              </el-form-item>
            </el-col>
            <el-col :xs="24" :sm="12" :md="6">
              <el-form-item label="知识点" required>
                <el-input v-model="updateForm.knowledge_point" placeholder="知识点名称" style="width: 100%" />
              </el-form-item>
            </el-col>
            <el-col :xs="24" :sm="12" :md="4">
              <el-form-item label="难度">
                <el-select v-model="updateForm.difficulty" style="width: 100%">
                  <el-option label="简单" value="easy" />
                  <el-option label="中等" value="medium" />
                  <el-option label="困难" value="hard" />
                </el-select>
              </el-form-item>
            </el-col>
            <el-col :xs="24" :sm="12" :md="5">
              <el-form-item label="答题结果" required>
                <el-radio-group v-model="updateForm.is_correct">
                  <el-radio :value="true">答对</el-radio>
                  <el-radio :value="false">答错</el-radio>
                </el-radio-group>
              </el-form-item>
            </el-col>
            <el-col :xs="24" :sm="12" :md="4">
              <el-form-item>
                <el-button type="primary" @click="handleUpdateMastery" :loading="updating">
                  更新
                </el-button>
              </el-form-item>
            </el-col>
          </el-row>
        </el-form>
      </el-card>

      <!-- 薄弱知识点提示 -->
      <el-alert
        v-if="weakPoints.length > 0"
        :title="`发现 ${weakPoints.length} 个薄弱知识点，建议重点练习`"
        type="warning"
        :closable="false"
        style="margin-bottom: 20px"
      >
        <template #default>
          <el-tag
            v-for="point in weakPoints.slice(0, 5)"
            :key="point.knowledge_point"
            type="danger"
            size="small"
            style="margin-right: 8px; margin-top: 8px"
          >
            {{ point.knowledge_point }} ({{ point.mastery_score }}分)
          </el-tag>
        </template>
      </el-alert>

      <div class="list-section">
        <h3>掌握度列表（共 {{ profiles.length }} 项）</h3>
        <div class="table-wrapper">
          <el-table :data="profiles" v-loading="loading" stripe>
            
            <template #empty>
              <el-empty description="暂无画像数据，请先查询或更新掌握度" />
            </template>

            <el-table-column prop="knowledge_point" label="知识点" min-width="180" />
            
            <el-table-column label="掌握度" width="200">
              <template #default="{ row }">
                <el-progress
                  :percentage="formatPercentage(row.mastery_score)"
                  :color="getScoreColor(row.mastery_score)"
                  :stroke-width="16"
                >
                  <template #default="{ percentage }">
                    <span style="font-size: 12px">{{ percentage }}%</span>
                  </template>
                </el-progress>
              </template>
            </el-table-column>
            
            <el-table-column label="等级" width="90">
              <template #default="{ row }">
                <el-tag :type="getLevelType(row.mastery_score)" size="small">
                  {{ getLevelText(row.mastery_score) }}
                </el-tag>
              </template>
            </el-table-column>

            <el-table-column label="趋势" width="80">
              <template #default="{ row }">
                <el-tag :type="getTrendType(row.trend)" size="small">
                  {{ getTrendText(row.trend) }}
                </el-tag>
              </template>
            </el-table-column>

            <el-table-column label="练习统计" width="150">
              <template #default="{ row }">
                <div class="practice-stats">
                  <span>总{{ row.practice_count || 0 }}次</span>
                  <span class="accuracy" :class="getAccuracyClass(row.accuracy)">
                    正确率{{ row.accuracy || 0 }}%
                  </span>
                </div>
              </template>
            </el-table-column>

            <el-table-column label="连续记录" width="100">
              <template #default="{ row }">
                <span v-if="row.streak_count > 0" style="color: #67c23a">
                  ✓ {{ row.streak_count }}连对
                </span>
                <span v-else-if="row.streak_count < 0" style="color: #f56c6c">
                  ✗ {{ Math.abs(row.streak_count) }}连错
                </span>
                <span v-else>-</span>
              </template>
            </el-table-column>
            
            <el-table-column label="操作" width="120" fixed="right">
              <template #default="{ row }">
                <el-button
                  type="primary"
                  size="small"
                  @click="showLearningCurve(row)"
                >
                  学习曲线
                </el-button>
              </template>
            </el-table-column>
          </el-table>
        </div>
      </div>

    </el-card>

    <!-- 学习曲线对话框 -->
    <el-dialog
      v-model="curveDialogVisible"
      title="学习曲线"
      width="700px"
    >
      <div v-if="currentCurve">
        <div class="curve-info">
          <el-descriptions :column="3" border>
            <el-descriptions-item label="知识点">{{ currentCurve.knowledge_point }}</el-descriptions-item>
            <el-descriptions-item label="当前掌握度">{{ currentCurve.current_mastery }}%</el-descriptions-item>
            <el-descriptions-item label="练习次数">{{ currentCurve.practice_count }}次</el-descriptions-item>
            <el-descriptions-item label="正确率">{{ currentCurve.accuracy }}%</el-descriptions-item>
            <el-descriptions-item label="趋势">{{ getTrendText(currentCurve.trend) }}</el-descriptions-item>
          </el-descriptions>
        </div>
        <div class="curve-chart">
          <div v-if="currentCurve.curve_data && currentCurve.curve_data.length > 0" class="chart-container">
            <div
              v-for="(point, index) in currentCurve.curve_data"
              :key="index"
              class="chart-point"
              :style="{ left: `${(index / (currentCurve.curve_data.length - 1 || 1)) * 100}%`, bottom: `${point.score}%` }"
              :title="`${new Date(point.timestamp).toLocaleString()}: ${point.score}分`"
            >
              <div class="point-dot"></div>
            </div>
            <div class="chart-line"></div>
          </div>
          <el-empty v-else description="暂无历史数据" />
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getStudentProfiles, updateMastery, getLearningCurve, getWeakPoints, getOverallStats } from '@/api/profile'

const loading = ref(false)
const updating = ref(false)

const searchForm = ref({
  student_id: 1,
  knowledge_point: ''
})

const updateForm = ref({
  student_id: 1,
  knowledge_point: '',
  is_correct: true,
  difficulty: 'medium'
})

const profiles = ref([])
const weakPoints = ref([])
const overallStats = ref({
  total_knowledge_points: 0,
  average_mastery: 0,
  total_practices: 0,
  overall_accuracy: 0,
  mastered_count: 0,
  learning_count: 0,
  weak_count: 0
})

// 学习曲线对话框
const curveDialogVisible = ref(false)
const currentCurve = ref(null)

const loadProfiles = async () => {
  if (!searchForm.value.student_id) {
    ElMessage.warning('请输入学生ID')
    return
  }
  
  loading.value = true
  try {
    const params = {}
    if (searchForm.value.knowledge_point) {
      params.knowledge_point = searchForm.value.knowledge_point
    }
    const [profilesRes, weakRes, statsRes] = await Promise.all([
      getStudentProfiles(searchForm.value.student_id, params),
      getWeakPoints(searchForm.value.student_id),
      getOverallStats(searchForm.value.student_id)
    ])
    profiles.value = profilesRes || []
    weakPoints.value = weakRes || []
    overallStats.value = statsRes || overallStats.value
  } catch (error) {
    console.error('加载画像失败:', error)
    ElMessage.error('加载数据失败')
  } finally {
    loading.value = false
  }
}

const resetSearch = () => {
  searchForm.value = {
    student_id: 1,
    knowledge_point: ''
  }
  profiles.value = []
  weakPoints.value = []
}

const handleUpdateMastery = async () => {
  if (!updateForm.value.student_id || !updateForm.value.knowledge_point) {
    ElMessage.warning('请填写完整知识点与学生ID')
    return
  }
  
  updating.value = true
  try {
    await updateMastery(updateForm.value)
    ElMessage.success('更新成功')
    
    if (searchForm.value.student_id === updateForm.value.student_id) {
      loadProfiles()
    }
  } catch (error) {
    console.error('更新失败:', error)
    ElMessage.error('更新失败')
  } finally {
    updating.value = false
  }
}

const showLearningCurve = async (row) => {
  try {
    const res = await getLearningCurve(searchForm.value.student_id, row.knowledge_point)
    currentCurve.value = res
    curveDialogVisible.value = true
  } catch (error) {
    ElMessage.error('获取学习曲线失败')
  }
}

const showStatsDialog = () => {
  // 可以扩展为显示更详细的统计图表
  ElMessage.info('整体统计功能可进一步扩展图表展示')
}

// 格式化工具函数
const formatPercentage = (score) => {
  const val = Number(score) || 0
  return Math.min(100, Math.max(0, val))
}

const getScoreColor = (score) => {
  if (score >= 80) return '#67c23a'
  if (score >= 60) return '#e6a23c'
  if (score >= 40) return '#f56c6c'
  return '#909399'
}

const getLevelType = (score) => {
  if (score >= 80) return 'success'
  if (score >= 60) return 'warning'
  if (score >= 40) return 'danger'
  return 'info'
}

const getLevelText = (score) => {
  if (score >= 80) return '优秀'
  if (score >= 60) return '良好'
  if (score >= 40) return '一般'
  return '待提高'
}

const getTrendType = (trend) => {
  const map = {
    'improving_fast': 'success',
    'improving': 'success',
    'stable': 'info',
    'declining': 'warning',
    'declining_fast': 'danger'
  }
  return map[trend] || 'info'
}

const getTrendText = (trend) => {
  const map = {
    'improving_fast': '快速提升',
    'improving': '进步中',
    'stable': '稳定',
    'declining': '下滑',
    'declining_fast': '快速下滑'
  }
  return map[trend] || '稳定'
}

const getAccuracyClass = (accuracy) => {
  if (accuracy >= 80) return 'high'
  if (accuracy >= 60) return 'medium'
  return 'low'
}

const formatDate = (dateStr) => {
  if (!dateStr) return '-'
  return new Date(dateStr).toLocaleString('zh-CN')
}

onMounted(() => {
  loadProfiles()
})
</script>

<style lang="scss" scoped>
.profile-page {
  max-width: 1400px;
  margin: 0 auto;
  
  .search-section {
    padding: 20px;
    background: #f5f7fa;
    border-radius: 4px;
  }
  
  .list-section {
    h3 {
      margin-bottom: 20px;
      font-weight: 500;
      color: #303133;
    }
  }
}
</style>