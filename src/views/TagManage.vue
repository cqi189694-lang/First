<template>
  <div class="tag-manage">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>🏷️ 标签管理</span>
          <el-button type="primary" @click="showCreateDialog = true">
            <el-icon><Plus /></el-icon>
            新建标签
          </el-button>
        </div>
      </template>

      <!-- 标签列表 -->
      <el-table :data="tags" v-loading="loading" stripe>
        <el-table-column label="标签" min-width="150">
          <template #default="{ row }">
            <el-tag :color="row.color" effect="dark" size="large">
              {{ row.name }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" min-width="180">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleEdit(row)">
              编辑
            </el-button>
            <el-button type="danger" link @click="handleDelete(row)">
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-empty v-if="!loading && !tags.length" description="暂无标签" />
    </el-card>

    <!-- 创建标签对话框 -->
    <el-dialog v-model="showCreateDialog" title="新建标签" width="400px">
      <el-form :model="createForm" label-width="80px">
        <el-form-item label="名称" required>
          <el-input v-model="createForm.name" placeholder="请输入标签名称" maxlength="50" show-word-limit />
        </el-form-item>
        <el-form-item label="颜色">
          <el-color-picker v-model="createForm.color" show-alpha />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreateDialog = false">取消</el-button>
        <el-button type="primary" @click="handleCreate" :loading="submitting">确定</el-button>
      </template>
    </el-dialog>

    <!-- 编辑标签对话框 -->
    <el-dialog v-model="showEditDialog" title="编辑标签" width="400px">
      <el-form :model="editForm" label-width="80px">
        <el-form-item label="名称" required>
          <el-input v-model="editForm.name" placeholder="请输入标签名称" maxlength="50" show-word-limit />
        </el-form-item>
        <el-form-item label="颜色">
          <el-color-picker v-model="editForm.color" show-alpha />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showEditDialog = false">取消</el-button>
        <el-button type="primary" @click="handleUpdate" :loading="submitting">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import { getTags, createTag, updateTag, deleteTag } from '@/api/tag'

const loading = ref(false)
const submitting = ref(false)
const tags = ref([])

// 创建标签
const showCreateDialog = ref(false)
const createForm = ref({
  name: '',
  color: '#409eff'
})

// 编辑标签
const showEditDialog = ref(false)
const editForm = ref({
  id: null,
  name: '',
  color: '#409eff'
})

// 加载标签列表
const loadTags = async () => {
  loading.value = true
  try {
    const res = await getTags()
    tags.value = res || []
  } catch (error) {
    console.error('加载标签失败:', error)
    ElMessage.error('加载标签失败')
  } finally {
    loading.value = false
  }
}

// 创建标签
const handleCreate = async () => {
  if (!createForm.value.name.trim()) {
    ElMessage.warning('请输入标签名称')
    return
  }
  submitting.value = true
  try {
    await createTag({
      name: createForm.value.name.trim(),
      color: createForm.value.color
    })
    ElMessage.success('创建成功')
    showCreateDialog.value = false
    createForm.value = { name: '', color: '#409eff' }
    await loadTags()
  } catch (error) {
    console.error('创建标签失败:', error)
    ElMessage.error(error.response?.data?.detail || '创建失败')
  } finally {
    submitting.value = false
  }
}

// 编辑
const handleEdit = (row) => {
  editForm.value = {
    id: row.id,
    name: row.name,
    color: row.color
  }
  showEditDialog.value = true
}

// 更新标签
const handleUpdate = async () => {
  if (!editForm.value.name.trim()) {
    ElMessage.warning('请输入标签名称')
    return
  }
  submitting.value = true
  try {
    await updateTag(editForm.value.id, {
      name: editForm.value.name.trim(),
      color: editForm.value.color
    })
    ElMessage.success('更新成功')
    showEditDialog.value = false
    await loadTags()
  } catch (error) {
    console.error('更新标签失败:', error)
    ElMessage.error(error.response?.data?.detail || '更新失败')
  } finally {
    submitting.value = false
  }
}

// 删除标签
const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除标签 "${row.name}" 吗？\n删除后该标签将从所有错题中移除。`,
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    await deleteTag(row.id)
    ElMessage.success('删除成功')
    await loadTags()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除标签失败:', error)
      ElMessage.error('删除失败')
    }
  }
}

// 格式化日期
const formatDate = (date) => {
  if (!date) return '-'
  return new Date(date).toLocaleString('zh-CN')
}

onMounted(() => {
  loadTags()
})
</script>

<style scoped lang="scss">
.tag-manage {
  padding: 20px;
  max-width: 1200px;
  margin: 0 auto;

  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
}
</style>
