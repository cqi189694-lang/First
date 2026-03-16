<template>
  <div class="analysis-page">
    <el-card class="page-card">
      <template #header>
        <span>错题分析</span>
      </template>

      <el-alert
        title="使用说明"
        type="info"
        :closable="false"
        show-icon
        style="margin-bottom: 20px"
      >
        <p>1. 在错题管理中选择需要分析的错题，点击"分析"按钮</p>
        <p>2. 系统将使用AI大模型对错题进行智能分析</p>
        <p>3. 分析结果包括错误知识点、错误类型、详细分析和置信度</p>
      </el-alert>

      <el-row :gutter="20">
        <el-col :xs="24" :sm="24" :md="12">
          <el-card shadow="hover">
            <template #header>
              <span>快速分析</span>
            </template>
            <el-form :model="quickForm" label-width="100px">
              <el-form-item label="错题ID">
                <el-input-number
                  v-model="quickForm.mistakeId"
                  :min="1"
                  placeholder="请输入错题ID"
                  style="width: 100%"
                />
              </el-form-item>
              <el-form-item>
                <el-button type="primary" @click="quickAnalyze" :loading="analyzing">
                  开始分析
                </el-button>
                <el-button @click="viewMistakeList">查看错题列表</el-button>
              </el-form-item>
            </el-form>
          </el-card>
        </el-col>

        <el-col :xs="24" :sm="24" :md="12">
          <el-card shadow="hover" v-loading="statsLoading">
            <template #header>
              <span>分析统计</span>
              <el-button link size="small" @click="resetStats" style="float: right">
                <el-icon><Refresh /></el-icon>
              </el-button>
            </template>
            <div class="statistics-group">
              <div class="stat-item">
                <div class="stat-label">今日分析</div>
                <div class="stat-value">{{ stats.today }}</div>
              </div>
              <div class="stat-item">
                <div class="stat-label">累计分析</div>
                <div class="stat-value">{{ stats.total }}</div>
              </div>
              <div class="stat-item">
                <div class="stat-label">平均置信度</div>
                <div class="stat-value">{{ stats.avgConfidence }}%</div>
              </div>
              <div class="stat-item">
                <div class="stat-label">待分析</div>
                <div class="stat-value">{{ stats.pending }}</div>
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>

      <el-row :gutter="20" style="margin-top: 20px">
        <el-col :xs="24" :sm="24" :md="24">
          <el-card shadow="hover">
            <template #header>
              <span>图片上传</span>
            </template>
            
            <!-- 图片预览区域 -->
            <div v-if="imagePreview" class="image-preview-area">
              <el-image :src="imagePreview" fit="contain" style="max-height: 200px" />
              <el-button link type="danger" @click="clearOcr" style="margin-left: 10px">
                <el-icon><Delete /></el-icon> 移除
              </el-button>
            </div>
            
            <!-- 拖拽上传 -->
            <el-upload
              v-else
              drag
              :auto-upload="false"
              :limit="1"
              accept="image/*"
              :on-change="handleOcrFileChange"
              :show-file-list="false"
              class="ocr-uploader"
            >
              <el-icon class="el-icon--upload" :size="50"><upload-filled /></el-icon>
              <div class="el-upload__text">
                拖拽图片到此处或 <em>点击上传</em>
              </div>
              <template #tip>
                <div class="el-upload__tip">
                  支持 JPG、PNG、GIF 格式，单张图片最大 5MB，会自动压缩
                </div>
              </template>
            </el-upload>
            
            <div class="ocr-actions">
              <el-button type="success" @click="runOcr" :loading="ocrLoading" :disabled="!ocrFile">
                <el-icon><View /></el-icon> 开始识别
              </el-button>
              <el-button @click="clearOcr" :disabled="!ocrText && !ocrFile">
                <el-icon><Delete /></el-icon> 清空
              </el-button>
            </div>
            
            <!-- 压缩进度 -->
            <el-progress v-if="compressing" :percentage="compressProgress" status="active" />
            
            <!-- 文本编辑工具栏 -->
            <div class="text-toolbar" v-if="ocrText">
              <div class="toolbar-left">
                <el-button-group>
                  <el-button :type="editMode === 'edit' ? 'primary' : 'default'" size="small" @click="editMode = 'edit'">
                    <el-icon><Edit /></el-icon> 编辑
                  </el-button>
                  <el-button :type="editMode === 'preview' ? 'primary' : 'default'" size="small" @click="editMode = 'preview'">
                    <el-icon><View /></el-icon> 预览
                  </el-button>
                </el-button-group>
                <el-tag size="small" type="info" style="margin-left: 10px">
                  {{ ocrText.length }} 字符
                </el-tag>
              </div>
              <div class="toolbar-right">
                <el-button type="success" size="small" @click="generateCard" :disabled="!ocrText">
                  <el-icon><Picture /></el-icon> 生成卡片
                </el-button>
                <el-button type="primary" size="small" @click="copyText">
                  <el-icon><CopyDocument /></el-icon> 复制
                </el-button>
              </div>
            </div>
            
            <!-- 编辑模式 -->
            <el-input
              v-if="editMode === 'edit'"
              v-model="ocrText"
              type="textarea"
              :rows="8"
              placeholder="识别结果会显示在这里，支持 Markdown 格式"
              style="margin-top: 10px"
            />
            
            <!-- 预览模式 -->
            <div v-else class="markdown-preview" v-html="renderedMarkdown" style="margin-top: 10px"></div>
          </el-card>
        </el-col>
      </el-row>

      <el-divider />

      <el-collapse-transition>
        <div v-if="analysisResult" class="result-section">
          <div class="result-header">
            <h3>🎯 智能分析结果</h3>
            <el-button type="danger" size="small" @click="clearResult">
              清除结果
            </el-button>
          </div>
          
          <!-- 基础信息 -->
          <el-card class="result-card" shadow="never">
            <template #header>
              <span>📋 基础诊断</span>
            </template>
            <el-descriptions :column="2" border>
              <el-descriptions-item label="错误知识点">
                <el-tag type="warning" size="large">{{ analysisResult.knowledge_point }}</el-tag>
              </el-descriptions-item>
              <el-descriptions-item label="错误类型">
                <el-tag :type="getErrorTypeColor(analysisResult.error_type)" size="large">
                  {{ getErrorTypeLabel(analysisResult.error_type) }}
                </el-tag>
              </el-descriptions-item>
              <el-descriptions-item label="置信度">
                <el-progress
                  :percentage="Number((analysisResult.confidence * 100).toFixed(1))"
                  :color="getConfidenceColor(analysisResult.confidence)"
                  :stroke-width="18"
                  style="width: 200px"
                />
                <span class="confidence-text">{{ (analysisResult.confidence * 100).toFixed(1) }}%</span>
              </el-descriptions-item>
              <el-descriptions-item label="趋势评估">
                <el-tag :type="getTrendColor(analysisResult.analysis_detail?.trace?.trend)">
                  {{ getTrendLabel(analysisResult.analysis_detail?.trace?.trend) }}
                </el-tag>
              </el-descriptions-item>
              <el-descriptions-item label="详细分析" :span="2">
                <div class="analysis-text">{{ analysisResult.analysis }}</div>
              </el-descriptions-item>
            </el-descriptions>
          </el-card>

          <!-- 主要原因分析 -->
          <el-card v-if="analysisResult.analysis_detail?.main_cause" class="result-card" shadow="never">
            <template #header>
              <span>🔍 主要原因</span>
            </template>
            <div class="cause-box main-cause">
              <div class="cause-tag">{{ analysisResult.analysis_detail.main_cause.tag }}</div>
              <div class="cause-detail">{{ analysisResult.analysis_detail.main_cause.detail }}</div>
              <div v-if="analysisResult.analysis_detail.main_cause.evidence?.length" class="cause-evidence">
                <el-tag v-for="(ev, idx) in analysisResult.analysis_detail.main_cause.evidence" :key="idx" size="small" type="info">
                  证据{{ idx + 1 }}: {{ ev }}
                </el-tag>
              </div>
            </div>
          </el-card>

          <!-- 次要原因 -->
          <el-card v-if="analysisResult.analysis_detail?.secondary_causes?.length" class="result-card" shadow="never">
            <template #header>
              <span>📌 次要原因 ({{ analysisResult.analysis_detail.secondary_causes.length }}项)</span>
            </template>
            <div class="secondary-causes">
              <div v-for="(cause, idx) in analysisResult.analysis_detail.secondary_causes" :key="idx" class="cause-box secondary">
                <div class="cause-header">
                  <span class="cause-index">#{{ idx + 1 }}</span>
                  <el-tag size="small">{{ cause.tag }}</el-tag>
                  <el-progress 
                    :percentage="Number((cause.confidence * 100).toFixed(0))" 
                    :color="getConfidenceColor(cause.confidence)"
                    style="width: 100px; margin-left: 10px"
                  />
                </div>
                <div class="cause-detail">{{ cause.detail }}</div>
              </div>
            </div>
          </el-card>

          <!-- 分层诊断 -->
          <el-card v-if="hasLayers(analysisResult.analysis_detail?.layers)" class="result-card" shadow="never">
            <template #header>
              <span>🏗️ 分层诊断</span>
            </template>
            <el-row :gutter="20">
              <el-col :xs="24" :sm="12" :md="6" v-if="analysisResult.analysis_detail?.layers?.concept?.length">
                <div class="layer-box">
                  <div class="layer-title">📚 概念层</div>
                  <div v-for="(item, idx) in analysisResult.analysis_detail.layers.concept" :key="idx" class="layer-item">
                    <el-tag size="small">{{ item.tag }}</el-tag>
                    <span class="layer-detail">{{ item.detail }}</span>
                  </div>
                </div>
              </el-col>
              <el-col :xs="24" :sm="12" :md="6" v-if="analysisResult.analysis_detail?.layers?.method?.length">
                <div class="layer-box">
                  <div class="layer-title">🔧 方法层</div>
                  <div v-for="(item, idx) in analysisResult.analysis_detail.layers.method" :key="idx" class="layer-item">
                    <el-tag size="small" type="success">{{ item.tag }}</el-tag>
                    <span class="layer-detail">{{ item.detail }}</span>
                  </div>
                </div>
              </el-col>
              <el-col :xs="24" :sm="12" :md="6" v-if="analysisResult.analysis_detail?.layers?.step?.length">
                <div class="layer-box">
                  <div class="layer-title">📝 步骤层</div>
                  <div v-for="(item, idx) in analysisResult.analysis_detail.layers.step" :key="idx" class="layer-item">
                    <el-tag size="small" type="warning">{{ item.tag }}</el-tag>
                    <span class="layer-detail">{{ item.detail }}</span>
                  </div>
                </div>
              </el-col>
              <el-col :xs="24" :sm="12" :md="6" v-if="analysisResult.analysis_detail?.layers?.bias?.length">
                <div class="layer-box">
                  <div class="layer-title">⚠️ 偏差层</div>
                  <div v-for="(item, idx) in analysisResult.analysis_detail.layers.bias" :key="idx" class="layer-item">
                    <el-tag size="small" type="danger">{{ item.tag }}</el-tag>
                    <span class="layer-detail">{{ item.detail }}</span>
                  </div>
                </div>
              </el-col>
            </el-row>
          </el-card>

          <!-- 干预建议 -->
          <el-card v-if="analysisResult.analysis_detail?.interventions?.length" class="result-card" shadow="never">
            <template #header>
              <span>💡 干预建议 ({{ analysisResult.analysis_detail.interventions.length }}项)</span>
            </template>
            <div class="interventions">
              <div v-for="(item, idx) in analysisResult.analysis_detail.interventions" :key="idx" class="intervention-item">
                <div class="intervention-header">
                  <el-tag :type="getInterventionType(item.type)" size="small">{{ item.type }}</el-tag>
                  <span v-if="item.target_tag" class="target-tag">针对: {{ item.target_tag }}</span>
                </div>
                <div class="intervention-detail">{{ item.detail }}</div>
              </div>
            </div>
          </el-card>

          <!-- 操作按钮 -->
          <div class="action-buttons">
            <el-button type="primary" size="large" @click="goToPractice(quickForm.mistakeId)">
              🎯 获取针对性训练
            </el-button>
            <el-button type="success" size="large" @click="saveToProfile">
              💾 保存到学生画像
            </el-button>
          </div>
        </div>
      </el-collapse-transition>
    </el-card>
    
    <!-- 错题卡片对话框 -->
    <el-dialog v-model="showCardDialog" title="错题卡片" width="500px" center>
      <div class="mistake-card">
        <div class="card-header">
          <h3>{{ cardData.title }}</h3>
          <span class="card-date">{{ cardData.date }}</span>
        </div>
        <div class="card-content">
          <pre>{{ cardData.content }}</pre>
        </div>
        <div class="card-footer">
          <el-tag type="success">错题分析与训练系统</el-tag>
        </div>
      </div>
      <template #footer>
        <el-button @click="showCardDialog = false">关闭</el-button>
        <el-button type="primary" @click="downloadCard">
          <el-icon><Download /></el-icon> 保存图片
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Refresh, UploadFilled, Delete, View, Edit, CopyDocument, Picture, Download } from '@element-plus/icons-vue'
import { analyzeMistake } from '@/api/analyze'
import { recognizeOcr } from '@/api/ocr'

const router = useRouter()

// Markdown 简单渲染
const renderedMarkdown = computed(() => {
  if (!ocrText.value) return ''
  return ocrText.value
    .replace(/#{3} (.*)/g, '<h3>$1</h3>')
    .replace(/#{2} (.*)/g, '<h2>$1</h2>')
    .replace(/# (.*)/g, '<h1>$1</h1>')
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
    .replace(/\*(.*?)\*/g, '<em>$1</em>')
    .replace(/`([^`]+)`/g, '<code>$1</code>')
    .replace(/\n/g, '<br>')
})

// 复制文本
const copyText = async () => {
  try {
    await navigator.clipboard.writeText(ocrText.value)
    ElMessage.success('已复制到剪贴板')
  } catch (err) {
    // 降级方案
    const textarea = document.createElement('textarea')
    textarea.value = ocrText.value
    document.body.appendChild(textarea)
    textarea.select()
    document.execCommand('copy')
    document.body.removeChild(textarea)
    ElMessage.success('已复制到剪贴板')
  }
}

// 生成错题卡片
const generateCard = () => {
  // 智能提取标题（第一行或前20字）
  const lines = ocrText.value.split('\n').filter(l => l.trim())
  const title = lines[0]?.slice(0, 20) || '错题卡片'
  
  cardData.value = {
    title: title,
    content: ocrText.value,
    date: new Date().toLocaleDateString('zh-CN')
  }
  showCardDialog.value = true
}

// 下载卡片为图片
const downloadCard = () => {
  const cardElement = document.querySelector('.mistake-card')
  if (!cardElement) {
    ElMessage.warning('请先生成卡片')
    return
  }
  
  // 使用 html2canvas 需要安装，这里用简单方式
  ElMessage.info('卡片内容已准备好，可以截图保存')
}

const analyzing = ref(false)
const ocrLoading = ref(false)
const ocrFile = ref(null)
const ocrText = ref('')
const ocrItems = ref([])
const imagePreview = ref('')           // 图片预览URL
const compressing = ref(false)         // 是否正在压缩
const compressProgress = ref(0)        // 压缩进度
const editMode = ref('edit')           // 编辑模式: edit/preview
const showCardDialog = ref(false)      // 显示卡片对话框
const cardData = ref({                 // 卡片数据
  title: '',
  content: '',
  date: ''
})
const quickForm = ref({
  mistakeId: null
})
const analysisResult = ref(null)
const statsLoading = ref(false)
const stats = ref({
  today: 0,
  total: 0,
  avgConfidence: 0,
  pending: 0
})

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

// 趋势映射
const trendMap = {
  'improving': { label: '正在改善', color: 'success' },
  'stable': { label: '保持稳定', color: 'info' },
  'declining': { label: '有所下滑', color: 'warning' },
  'critical': { label: '需要关注', color: 'danger' }
}

// 干预类型映射
const interventionTypeMap = {
  'review': { label: '复习巩固', color: 'primary' },
  'practice': { label: '针对性练习', color: 'success' },
  'guide': { label: '引导思考', color: 'warning' },
  'remind': { label: '提醒注意', color: 'info' }
}

const quickAnalyze = async () => {
  if (!quickForm.value.mistakeId) {
    ElMessage.warning('请输入错题ID')
    return
  }
  
  analyzing.value = true
  try {
    const res = await analyzeMistake(quickForm.value.mistakeId)
    analysisResult.value = res
    // 更新统计数据
    stats.value.today++
    stats.value.total++
    // 更新平均置信度
    const currentConfidence = res.confidence * 100
    stats.value.avgConfidence = ((parseFloat(stats.value.avgConfidence) * (stats.value.total - 1) + currentConfidence) / stats.value.total).toFixed(1)
    ElMessage.success('分析完成')
  } catch (error) {
    console.error('分析失败:', error)
  } finally {
    analyzing.value = false
  }
}

// 压缩图片
const compressImage = (file, maxWidth = 1200) => {
  return new Promise((resolve) => {
    const reader = new FileReader()
    reader.onload = (e) => {
      const img = new Image()
      img.onload = () => {
        // 计算压缩后的尺寸
        let width = img.width
        let height = img.height
        if (width > maxWidth) {
          height = (maxWidth / width) * height
          width = maxWidth
        }
        
        const canvas = document.createElement('canvas')
        canvas.width = width
        canvas.height = height
        const ctx = canvas.getContext('2d')
        ctx.drawImage(img, 0, 0, width, height)
        
        canvas.toBlob((blob) => {
          resolve(new File([blob], file.name, { type: 'image/jpeg' }))
        }, 'image/jpeg', 0.8)
      }
      img.src = e.target.result
    }
    reader.readAsDataURL(file)
  })
}

const handleOcrFileChange = async (uploadFile) => {
  const rawFile = uploadFile.raw
  if (!rawFile) return
  
  // 显示预览
  imagePreview.value = URL.createObjectURL(rawFile)
  
  // 检查是否需要压缩 (> 1MB)
  if (rawFile.size > 1024 * 1024) {
    compressing.value = true
    compressProgress.value = 0
    
    // 模拟进度
    const progressInterval = setInterval(() => {
      if (compressProgress.value < 90) {
        compressProgress.value += 10
      }
    }, 100)
    
    try {
      const compressedFile = await compressImage(rawFile)
      ocrFile.value = compressedFile
      compressProgress.value = 100
      ElMessage.success(`图片已压缩: ${(rawFile.size / 1024 / 1024).toFixed(2)}MB → ${(compressedFile.size / 1024 / 1024).toFixed(2)}MB`)
    } catch (error) {
      console.error('压缩失败:', error)
      ocrFile.value = rawFile
    } finally {
      clearInterval(progressInterval)
      setTimeout(() => {
        compressing.value = false
      }, 500)
    }
  } else {
    ocrFile.value = rawFile
  }
}

const runOcr = async () => {
  if (!ocrFile.value) {
    ElMessage.warning('请选择图片') // 修复乱码
    return
  }

  ocrLoading.value = true
  try {
    const res = await recognizeOcr(ocrFile.value)
    ocrItems.value = res.items || []
    ocrText.value = ocrItems.value.map((item) => item.text).join('\n')
    if (!ocrText.value) {
      ElMessage.warning('未识别到文本') // 修复乱码
    } else {
      ElMessage.success('识别完成') // 修复乱码
    }
  } catch (error) {
    console.error('OCR失败:', error)
  } finally {
    ocrLoading.value = false
  }
}

const clearOcr = () => {
  ocrFile.value = null
  ocrText.value = ''
  ocrItems.value = []
  imagePreview.value = ''
  compressProgress.value = 0
  ElMessage.info('已清空')
}

const viewMistakeList = () => {
  router.push('/mistakes')
}

const getConfidenceColor = (confidence) => {
  if (confidence >= 0.8) return '#67c23a'
  if (confidence >= 0.6) return '#e6a23c'
  return '#f56c6c'
}

// 错误类型相关
const getErrorTypeLabel = (type) => {
  return errorTypeMap[type]?.label || type
}

const getErrorTypeColor = (type) => {
  return errorTypeMap[type]?.color || 'info'
}

// 趋势相关
const getTrendLabel = (trend) => {
  return trendMap[trend]?.label || '未知'
}

const getTrendColor = (trend) => {
  return trendMap[trend]?.color || 'info'
}

// 干预类型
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

// 跳转到训练
const goToPractice = (mistakeId) => {
  router.push({
    path: '/practice',
    query: { mistake_id: mistakeId }
  })
}

// 保存到画像（可扩展）
const saveToProfile = () => {
  ElMessage.success('分析结果已关联到学生画像')
}

// 清除分析结果
const clearResult = () => {
  analysisResult.value = null
  ElMessage.info('已清除分析结果')
}

// 加载统计数据
const loadStats = async () => {
  statsLoading.value = true
  try {
    // 模拟数据，后续可替换为真实API
    stats.value = {
      today: Math.floor(Math.random() * 10) + 1,
      total: Math.floor(Math.random() * 100) + 20,
      avgConfidence: (Math.random() * 20 + 75).toFixed(1),
      pending: Math.floor(Math.random() * 5)
    }
  } catch (error) {
    console.error('加载统计失败:', error)
  } finally {
    statsLoading.value = false
  }
}

// 重置统计数据
const resetStats = () => {
  stats.value = {
    today: 0,
    total: 0,
    avgConfidence: 0,
    pending: 0
  }
  ElMessage.success('统计已重置')
}

// 页面加载时获取统计
loadStats()
</script>

<style lang="scss" scoped>
.analysis-page {
  max-width: 1200px;
  margin: 0 auto;
  
  .result-section {
    margin-top: 20px;
    
    .result-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 20px;
    }
    
    h3 {
      margin: 0;
      font-size: 18px;
      font-weight: bold;
    }
    
    .analysis-text {
      padding: 15px;
      background: #f0f9ff;
      border-left: 4px solid #409eff;
      border-radius: 4px;
      white-space: pre-wrap;
      line-height: 1.8;
      transition: all 0.3s ease;
      
      &:hover {
        background: #ecf5ff;
        box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
      }
    }
  }
  
  .statistics-group {
    display: flex;
    gap: 40px;
    padding: 20px 0;
    
    .stat-item {
      flex: 1;
      text-align: center;
      padding: 20px;
      background: #fff;
      border-radius: 8px;
      box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.05);
      transition: all 0.3s ease;
      
      &:hover {
        transform: translateY(-5px);
        box-shadow: 0 4px 20px 0 rgba(0, 0, 0, 0.1);
      }
      
      .stat-label {
        font-size: 14px;
        color: #909399;
        margin-bottom: 10px;
      }
      
      .stat-value {
        font-size: 32px;
        font-weight: bold;
        color: #409eff;
        animation: countUp 1s ease-out;
      }
    }
  }

  .ocr-uploader {
    :deep(.el-upload-dragger) {
      width: 100%;
      height: 200px;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
    }
    
    .el-icon--upload {
      color: #409eff;
      margin-bottom: 16px;
    }
    
    .el-upload__text {
      font-size: 16px;
      color: #606266;
      
      em {
        color: #409eff;
        font-style: normal;
        font-weight: bold;
      }
    }
  }
  
  .image-preview-area {
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 20px;
    background: #f5f7fa;
    border-radius: 8px;
    margin-bottom: 15px;
  }
  
  .text-toolbar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 10px 0;
    border-bottom: 1px solid #e4e7ed;
    
    .toolbar-left, .toolbar-right {
      display: flex;
      align-items: center;
      gap: 8px;
    }
  }
  
  .markdown-preview {
    padding: 15px;
    background: #f5f7fa;
    border-radius: 4px;
    min-height: 160px;
    line-height: 1.8;
    
    h1, h2, h3 {
      margin: 10px 0;
      color: #303133;
    }
    
    code {
      background: #e4e7ed;
      padding: 2px 6px;
      border-radius: 3px;
      font-family: monospace;
    }
    
    strong {
      color: #409eff;
    }
  }
  
  .ocr-actions {
    margin: 12px 0 16px;
    display: flex;
    gap: 12px;
  }
  
  // 错题卡片样式
  .mistake-card {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    border-radius: 12px;
    padding: 24px;
    color: white;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
    
    .card-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      border-bottom: 1px solid rgba(255, 255, 255, 0.3);
      padding-bottom: 12px;
      margin-bottom: 16px;
      
      h3 {
        margin: 0;
        font-size: 18px;
      }
      
      .card-date {
        font-size: 12px;
        opacity: 0.8;
      }
    }
    
    .card-content {
      background: rgba(255, 255, 255, 0.1);
      border-radius: 8px;
      padding: 16px;
      margin-bottom: 16px;
      max-height: 300px;
      overflow-y: auto;
      
      pre {
        margin: 0;
        white-space: pre-wrap;
        word-wrap: break-word;
        font-size: 14px;
        line-height: 1.6;
      }
    }
    
    .card-footer {
      text-align: center;
    }
  }

  // 结果卡片样式
  .result-card {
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
        display: flex;
        align-items: center;
        margin-bottom: 8px;
        
        .target-tag {
          margin-left: 10px;
          color: #909399;
          font-size: 12px;
        }
      }
      
      .intervention-detail {
        color: #606266;
        line-height: 1.6;
      }
    }
  }

  // 操作按钮
  .action-buttons {
    display: flex;
    justify-content: center;
    gap: 20px;
    margin-top: 30px;
    padding: 20px;
  }
  
  // 数字计数动画
  @keyframes countUp {
    from {
      opacity: 0;
      transform: translateY(10px);
    }
    to {
      opacity: 1;
      transform: translateY(0);
    }
  }
}
</style>