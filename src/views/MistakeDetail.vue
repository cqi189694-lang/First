<template>
  <div class="mistake-detail">
    <el-card v-loading="loading">
      <template #header>
        <div class="card-header">
          <el-button @click="$router.back()">
            <el-icon><ArrowLeft /></el-icon>
            返回
          </el-button>
          <span>错题详情</span>
          <el-button type="primary" @click="handleAnalyze" :loading="analyzing">
            {{ analyzing ? '分析中...' : '开始分析' }}
          </el-button>
        </div>
      </template>

      <div v-if="mistake" class="detail-content">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="题目ID">{{ mistake.id }}</el-descriptions-item>
          <el-descriptions-item label="学生">
            {{ mistake.student_name || '未知' }}
          </el-descriptions-item>
          <el-descriptions-item label="创建时间">
            {{ formatDate(mistake.created_at) }}
          </el-descriptions-item>
          <el-descriptions-item label="题目内容" :span="2">
            <div class="question-text">{{ mistake.question }}</div>
          </el-descriptions-item>
          <el-descriptions-item label="正确答案">
            <el-tag type="success">{{ mistake.correct_answer }}</el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="学生答案">
            <el-tag type="danger">{{ mistake.student_answer }}</el-tag>
          </el-descriptions-item>
        </el-descriptions>

        <!-- 标签管理 -->
        <el-divider />
        <div class="tags-section">
          <div class="section-header">
            <h3>🏷️ 标签</h3>
            <el-button type="primary" size="small" @click="showAddTag = true; loadAllTags()">
              <el-icon><Plus /></el-icon>
              添加标签
            </el-button>
          </div>
          <div v-if="mistakeTags.length" class="tags-list">
            <el-tag
              v-for="tag in mistakeTags"
              :key="tag.id"
              :color="tag.color"
              effect="dark"
              closable
              @close="handleRemoveTag(tag.id)"
              :title="tag.note"
            >
              {{ tag.name }}
            </el-tag>
          </div>
          <el-empty v-else description="暂无标签" :image-size="60" />
        </div>

        <!-- 添加标签对话框 -->
        <el-dialog v-model="showAddTag" title="添加标签" width="400px">
          <el-form>
            <el-form-item label="选择标签">
              <el-select v-model="selectedTagId" placeholder="请选择标签" style="width: 100%">
                <el-option
                  v-for="tag in allTags"
                  :key="tag.id"
                  :label="tag.name"
                  :value="tag.id"
                >
                  <el-tag :color="tag.color" size="small" effect="dark">{{ tag.name }}</el-tag>
                </el-option>
              </el-select>
            </el-form-item>
            <el-form-item label="备注">
              <el-input v-model="tagNote" type="textarea" placeholder="可选：添加备注" />
            </el-form-item>
          </el-form>
          <template #footer>
            <el-button @click="showAddTag = false">取消</el-button>
            <el-button type="primary" @click="handleAddTag">确定</el-button>
          </template>
        </el-dialog>

        <el-divider v-if="mistake.analysis" />

        <div v-if="mistake.analysis" class="analysis-section">
          <h3>🎯 智能分析结果</h3>
          
          <!-- 基础诊断 -->
          <el-card class="detail-card" shadow="never">
            <template #header>
              <span>📋 基础诊断</span>
            </template>
            <el-descriptions :column="2" border>
              <el-descriptions-item label="错误知识点">
                <el-tag type="warning" size="large">{{ mistake.knowledge_point }}</el-tag>
              </el-descriptions-item>
              <el-descriptions-item label="错误类型">
                <el-tag :type="getErrorTypeColor(mistake.error_type)" size="large">
                  {{ getErrorTypeLabel(mistake.error_type) }}
                </el-tag>
              </el-descriptions-item>
              <el-descriptions-item label="置信度" :span="2">
                <el-progress
                  :percentage="Number((mistake.confidence * 100).toFixed(1))"
                  :color="getConfidenceColor(mistake.confidence)"
                  :stroke-width="18"
                  style="width: 300px; display: inline-block"
                />
                <span class="confidence-text">{{ (mistake.confidence * 100).toFixed(1) }}%</span>
              </el-descriptions-item>
              <el-descriptions-item label="详细分析" :span="2">
                <div class="analysis-text">{{ mistake.analysis }}</div>
              </el-descriptions-item>
            </el-descriptions>
          </el-card>

          <!-- 主要原因 -->
          <el-card v-if="mistake.analysis_detail?.main_cause" class="detail-card" shadow="never">
            <template #header>
              <span>🔍 主要原因</span>
            </template>
            <div class="cause-box main-cause">
              <div class="cause-tag">{{ mistake.analysis_detail.main_cause.tag }}</div>
              <div class="cause-detail">{{ mistake.analysis_detail.main_cause.detail }}</div>
              <div v-if="mistake.analysis_detail.main_cause.evidence?.length" class="cause-evidence">
                <el-tag v-for="(ev, idx) in mistake.analysis_detail.main_cause.evidence" :key="idx" size="small" type="info">
                  证据{{ idx + 1 }}: {{ ev }}
                </el-tag>
              </div>
            </div>
          </el-card>

          <!-- 次要原因 -->
          <el-card v-if="mistake.analysis_detail?.secondary_causes?.length" class="detail-card" shadow="never">
            <template #header>
              <span>📌 次要原因 ({{ mistake.analysis_detail.secondary_causes.length }}项)</span>
            </template>
            <div class="secondary-causes">
              <div v-for="(cause, idx) in mistake.analysis_detail.secondary_causes" :key="idx" class="cause-box secondary">
                <div class="cause-header">
                  <span class="cause-index">#{{ idx + 1 }}</span>
                  <el-tag size="small">{{ cause.tag }}</el-tag>
                </div>
                <div class="cause-detail">{{ cause.detail }}</div>
              </div>
            </div>
          </el-card>

          <!-- 分层诊断 -->
          <el-card v-if="hasLayers(mistake.analysis_detail?.layers)" class="detail-card" shadow="never">
            <template #header>
              <span>🏗️ 分层诊断</span>
            </template>
            <el-row :gutter="20">
              <el-col :xs="24" :sm="12" :md="6" v-if="mistake.analysis_detail?.layers?.concept?.length">
                <div class="layer-box">
                  <div class="layer-title">📚 概念层</div>
                  <div v-for="(item, idx) in mistake.analysis_detail.layers.concept" :key="idx" class="layer-item">
                    <el-tag size="small">{{ item.tag }}</el-tag>
                    <span class="layer-detail">{{ item.detail }}</span>
                  </div>
                </div>
              </el-col>
              <el-col :xs="24" :sm="12" :md="6" v-if="mistake.analysis_detail?.layers?.method?.length">
                <div class="layer-box">
                  <div class="layer-title">🔧 方法层</div>
                  <div v-for="(item, idx) in mistake.analysis_detail.layers.method" :key="idx" class="layer-item">
                    <el-tag size="small" type="success">{{ item.tag }}</el-tag>
                    <span class="layer-detail">{{ item.detail }}</span>
                  </div>
                </div>
              </el-col>
              <el-col :xs="24" :sm="12" :md="6" v-if="mistake.analysis_detail?.layers?.step?.length">
                <div class="layer-box">
                  <div class="layer-title">📝 步骤层</div>
                  <div v-for="(item, idx) in mistake.analysis_detail.layers.step" :key="idx" class="layer-item">
                    <el-tag size="small" type="warning">{{ item.tag }}</el-tag>
                    <span class="layer-detail">{{ item.detail }}</span>
                  </div>
                </div>
              </el-col>
              <el-col :xs="24" :sm="12" :md="6" v-if="mistake.analysis_detail?.layers?.bias?.length">
                <div class="layer-box">
                  <div class="layer-title">⚠️ 偏差层</div>
                  <div v-for="(item, idx) in mistake.analysis_detail.layers.bias" :key="idx" class="layer-item">
                    <el-tag size="small" type="danger">{{ item.tag }}</el-tag>
                    <span class="layer-detail">{{ item.detail }}</span>
                  </div>
                </div>
              </el-col>
            </el-row>
          </el-card>

          <!-- 干预建议 -->
          <el-card v-if="mistake.analysis_detail?.interventions?.length" class="detail-card" shadow="never">
            <template #header>
              <span>💡 干预建议 ({{ mistake.analysis_detail.interventions.length }}项)</span>
            </template>
            <div class="interventions">
              <div v-for="(item, idx) in mistake.analysis_detail.interventions" :key="idx" class="intervention-item">
                <div class="intervention-header">
                  <el-tag :type="getInterventionType(item.type)" size="small">{{ item.type }}</el-tag>
                </div>
                <div class="intervention-detail">{{ item.detail }}</div>
              </div>
            </div>
          </el-card>

          <div class="action-buttons">
            <el-button type="success" size="large" @click="goToPractice">
              🎯 推荐训练题目
            </el-button>
          </div>
        </div>

        <el-empty v-else description="尚未进行分析，请点击上方'开始分析'按钮" />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowLeft, Plus } from '@element-plus/icons-vue'
import { getMistake } from '@/api/mistake'
import { analyzeMistake } from '@/api/analyze'
import { getMistakeTags, getTags, addTagToMistake, removeTagFromMistake } from '@/api/tag'

const route = useRoute()
const router = useRouter()

const loading = ref(false)
const analyzing = ref(false)
const mistake = ref(null)

// 标签相关
const mistakeTags = ref([])
const allTags = ref([])
const selectedTagId = ref(null)
const tagNote = ref('')
const showAddTag = ref(false)

const loadDetail = async () => {
  loading.value = true
  try {
    const res = await getMistake(route.params.id)
    console.log('加载错题详情:', res)
    console.log('analysis:', res.analysis)
    console.log('analysis_detail:', res.analysis_detail)
    mistake.value = res
    // 加载标签
    await loadMistakeTags()
  } catch (error) {
    console.error('加载错题详情失败:', error)
    ElMessage.error('加载失败')
  } finally {
    loading.value = false
  }
}

// 加载错题标签
const loadMistakeTags = async () => {
  try {
    const res = await getMistakeTags(route.params.id)
    mistakeTags.value = res || []
  } catch (error) {
    console.error('加载标签失败:', error)
  }
}

// 加载所有可用标签
const loadAllTags = async () => {
  try {
    const res = await getTags()
    allTags.value = res || []
  } catch (error) {
    console.error('加载标签列表失败:', error)
  }
}

// 添加标签到错题
const handleAddTag = async () => {
  if (!selectedTagId.value) {
    ElMessage.warning('请选择标签')
    return
  }
  try {
    await addTagToMistake(route.params.id, {
      tag_id: selectedTagId.value,
      note: tagNote.value
    })
    ElMessage.success('添加标签成功')
    await loadMistakeTags()
    showAddTag.value = false
    selectedTagId.value = null
    tagNote.value = ''
  } catch (error) {
    console.error('添加标签失败:', error)
    ElMessage.error('添加标签失败')
  }
}

// 从错题移除标签
const handleRemoveTag = async (tagId) => {
  try {
    await removeTagFromMistake(route.params.id, tagId)
    ElMessage.success('移除标签成功')
    await loadMistakeTags()
  } catch (error) {
    console.error('移除标签失败:', error)
    ElMessage.error('移除标签失败')
  }
}

const handleAnalyze = async () => {
  analyzing.value = true
  try {
    await analyzeMistake(route.params.id)
    ElMessage.success('分析完成')
    await loadDetail()
  } catch (error) {
    console.error('分析失败:', error)
  } finally {
    analyzing.value = false
  }
}

const goToPractice = () => {
  router.push({
    path: '/practice',
    query: { mistake_id: mistake.value.id }
  })
}

const formatDate = (dateStr) => {
  if (!dateStr) return '-'
  return new Date(dateStr).toLocaleString('zh-CN')
}

const getConfidenceColor = (confidence) => {
  if (confidence >= 0.8) return '#67c23a'
  if (confidence >= 0.6) return '#e6a23c'
  return '#f56c6c'
}

// 错误类型映射
const errorTypeMap = {
  'CONCEPT_MISSING': { label: '概念缺失', color: 'danger' },
  'CONCEPT_CONFUSION': { label: '概念混淆', color: 'danger' },
  'CONCEPT_BOUNDARY': { label: '概念边界不清', color: 'warning' },
  'METHOD_MISMATCH': { label: '方法不匹配', color: 'warning' },
  'STRATEGY_LACK': { label: '缺乏策略', color: 'warning' },
  'STEP_OMISSION': { label: '步骤遗漏', color: 'info' },
  'CALC_ERROR': { label: '计算错误', color: 'info' },
  'TRANSFORM_ERROR': { label: '转换错误', color: 'info' },
  'LOGIC_ERROR': { label: '逻辑错误', color: 'danger' },
  'MISREAD_CONDITION': { label: '条件误读', color: 'warning' },
  'SYMBOL_MISUSE': { label: '符号误用', color: 'info' },
  'NEGATIVE_TRANSFER': { label: '负迁移', color: 'warning' },
  'PATTERN_OVERFIT': { label: '模式过拟合', color: 'warning' },
  'EXPRESSION_UNCLEAR': { label: '表达不清', color: 'info' },
  'ANSWER_FORMAT': { label: '答案格式', color: 'info' }
}

const getErrorTypeLabel = (type) => {
  return errorTypeMap[type]?.label || type
}

const getErrorTypeColor = (type) => {
  return errorTypeMap[type]?.color || 'info'
}

// 干预类型映射
const interventionTypeMap = {
  'review': { label: '复习巩固', color: 'primary' },
  'practice': { label: '针对性练习', color: 'success' },
  'guide': { label: '引导思考', color: 'warning' },
  'remind': { label: '提醒注意', color: 'info' }
}

const getInterventionType = (type) => {
  return interventionTypeMap[type]?.color || 'info'
}

// 检查是否有分层数据
const hasLayers = (layers) => {
  if (!layers) return false
  return (layers.concept?.length > 0) || 
         (layers.method?.length > 0) || 
         (layers.step?.length > 0) || 
         (layers.bias?.length > 0)
}

onMounted(() => {
  loadDetail()
})
</script>

<style lang="scss" scoped>
.mistake-detail {
  max-width: 1200px;
  margin: 0 auto;
  
  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  
  .detail-content {
    .question-text {
      padding: 10px;
      background: #f5f7fa;
      border-radius: 4px;
      white-space: pre-wrap;
      line-height: 1.6;
    }
    
    .analysis-section {
      margin-top: 20px;
      
      h3 {
        margin-bottom: 20px;
        color: #303133;
      }
      
      .analysis-text {
        padding: 15px;
        background: #f0f9ff;
        border-left: 4px solid #409eff;
        border-radius: 4px;
        white-space: pre-wrap;
        line-height: 1.8;
      }
      
      .action-buttons {
        margin-top: 20px;
        text-align: center;
      }
    }
  }

  // 详情卡片样式
  .detail-card {
    margin-bottom: 20px;
    
    :deep(.el-card__header) {
      font-weight: bold;
      font-size: 16px;
    }
  }

  .confidence-text {
    margin-left: 10px;
    font-weight: bold;
    color: #606266;
  }

  // 原因分析样式
  .cause-box {
    padding: 15px;
    border-radius: 8px;
    margin-bottom: 10px;
    
    &.main-cause {
      background: #fdf6ec;
      border-left: 4px solid #e6a23c;
    }
    
    &.secondary {
      background: #f4f4f5;
      border-left: 4px solid #909399;
    }
    
    .cause-tag {
      font-weight: bold;
      color: #e6a23c;
      margin-bottom: 8px;
    }
    
    .cause-detail {
      color: #606266;
      line-height: 1.6;
      margin-bottom: 10px;
    }
    
    .cause-evidence {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
    }
    
    .cause-header {
      display: flex;
      align-items: center;
      margin-bottom: 8px;
      
      .cause-index {
        font-weight: bold;
        color: #909399;
        margin-right: 8px;
      }
    }
  }

  // 分层诊断样式
  .layer-box {
    padding: 15px;
    background: #f5f7fa;
    border-radius: 8px;
    margin-bottom: 10px;
    
    .layer-title {
      font-weight: bold;
      margin-bottom: 10px;
      color: #303133;
    }
    
    .layer-item {
      display: flex;
      align-items: flex-start;
      gap: 8px;
      margin-bottom: 8px;
      padding: 8px;
      background: white;
      border-radius: 4px;
      
      .el-tag {
        flex-shrink: 0;
      }
      
      .layer-detail {
        flex: 1;
        font-size: 13px;
        color: #606266;
        line-height: 1.5;
      }
    }
    
    .layer-tag {
      margin: 4px;
    }
  }

  // 干预建议样式
  .interventions {
    .intervention-item {
      padding: 15px;
      background: #f0f9ff;
      border-radius: 8px;
      margin-bottom: 10px;
      border-left: 4px solid #409eff;
      
      .intervention-header {
        margin-bottom: 8px;
      }
      
      .intervention-detail {
        color: #606266;
        line-height: 1.6;
      }
    }
  }

  // 标签管理样式
  .tags-section {
    margin: 20px 0;
    
    .section-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 15px;
      
      h3 {
        margin: 0;
        color: #303133;
      }
    }
    
    .tags-list {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      
      .el-tag {
        cursor: pointer;
      }
    }
  }
}
</style>

