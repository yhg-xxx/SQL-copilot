<template>
  <transition name="dialog-fly">
    <div v-if="dialogVisible" class="dialog-wrapper" :style="wrapperStyle">
      <div class="dialog-overlay" @click="handleClose"></div>
      <div ref="dialogRef" class="dialog-content-wrapper" :style="dialogStyle">
        <div class="dialog-header">
          <span class="dialog-title">总结模板设置</span>
          <el-button type="text" class="close-btn" @click="handleClose">
            <el-icon><Close /></el-icon>
          </el-button>
        </div>
        <div v-loading="loading" class="dialog-body">
          <div class="two-column-layout">
            <!-- Left Column: All Templates with Checkbox -->
            <div class="column available-column">
              <div class="column-header">
                <el-icon class="column-icon"><Document /></el-icon>
                <span class="column-title">模板列表</span>
                <el-checkbox
              :model-value="isAllSelected"
              @change="handleSelectAll"
              class="select-all-checkbox"
            >
              全选
            </el-checkbox>
          </div>
          <div class="template-list">
            <div
              v-for="template in templates"
              :key="template.id"
              class="template-item compact-item"
            >
              <el-checkbox
                :model-value="isTemplateEnabled(template.id)"
                @change="handleToggle(template.id, $event)"
                class="template-checkbox"
              />
              <div class="template-name">{{ template.name }}</div>
            </div>
            <div v-if="templates.length === 0" class="empty-state">
              暂无可用模板
            </div>
          </div>
        </div>

        <!-- Right Column: Active Templates -->
        <div class="column active-column">
          <div class="column-header">
            <el-icon class="column-icon"><SuccessFilled /></el-icon>
            <span class="column-title">已激活模板</span>
          </div>
          <div class="template-list">
            <div
              v-for="(template, index) in activeTemplates"
              :key="template.id"
              class="template-item-wrapper"
            >
              <div
                class="template-item"
                draggable="true"
                @dragstart="handleDragStart($event, template, 'active')"
                @dragend="handleDragEnd"
                @dragover.prevent="handleDragOver($event, index)"
                @drop="handleDrop($event, index)"
              >
                <div class="drag-handle">
                  <el-icon><Rank /></el-icon>
                </div>
                <div class="sort-indicator">{{ index + 1 }}</div>
                <div class="template-info">
                  <div class="template-name">{{ template.name }}</div>
                </div>
                <el-button
                  type="text"
                  @click="toggleExpand(template.id)"
                  class="expand-btn"
                >
                  <el-icon>
                    <ArrowDown v-if="expandedTemplateIds.has(template.id)" />
                    <ArrowRight v-else />
                  </el-icon>
                </el-button>
              </div>
              <div v-if="expandedTemplateIds.has(template.id)" class="template-detail">
                <div class="detail-title" v-html="formatTitle(template.section_title)"></div>
                <div class="detail-content" v-html="formatContent(template.prompt_content)"></div>
              </div>
            </div>
            <div v-if="activeTemplates.length === 0" class="empty-state">
              <div class="empty-icon"><el-icon><Plus /></el-icon></div>
              <div>在左侧开启开关以激活模板</div>
            </div>
          </div>
        </div>
      </div>

      <!-- Preview Area -->
      <div v-if="previewTemplate" class="preview-section">
        <div class="section-title">
          <el-icon class="title-icon"><View /></el-icon>
          <span>模板预览</span>
          <el-button type="text" @click="previewTemplate = null" class="close-preview">
            <el-icon><Close /></el-icon>
          </el-button>
        </div>
        <div class="preview-content">
          <div class="preview-label">内容:</div>
          <div class="preview-value preview-text" v-html="formatContent(previewTemplate.prompt_content)"></div>
        </div>
      </div>

      <!-- Footer -->
      <div class="dialog-footer">
        <el-button @click="handleClose">取消</el-button>
        <el-button type="primary" @click="handleSave" :loading="saving">
          保存设置
        </el-button>
      </div>
    </div>
  </div>
</div>
</transition>
</template>

<script setup>
import { ref, computed, watch, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import { Document, View, Rank, SuccessFilled, Plus, Close, ArrowRight, ArrowDown } from '@element-plus/icons-vue'
import axios from 'axios'

const props = defineProps({
  modelValue: {
    type: Boolean,
    default: false
  },
  startPosition: {
    type: Object,
    default: null
  }
})

const emit = defineEmits(['update:modelValue', 'saved'])

const dialogVisible = computed({
  get: () => props.modelValue,
  set: (val) => emit('update:modelValue', val)
})

const dialogRef = ref(null)
const isAnimating = ref(false)
const isClosing = ref(false)
const startPos = ref(null)

watch(() => props.modelValue, async (newVal) => {
  if (newVal) {
    startPos.value = props.startPosition
    isAnimating.value = true
    await nextTick()
  } else {
    isAnimating.value = false
  }
})

const wrapperStyle = computed(() => {
  return {
    display: dialogVisible.value ? 'block' : 'none'
  }
})

const dialogStyle = ref({})

watch(() => props.modelValue, async (newVal) => {
  if (newVal) {
    isClosing.value = false
    startPos.value = props.startPosition
    isAnimating.value = true
    
    const targetWidth = 1100
    const targetHeight = 600
    const targetLeft = (window.innerWidth - targetWidth) / 2
    const targetTop = (window.innerHeight - targetHeight) / 2
    
    if (startPos.value) {
      dialogStyle.value = {
        width: `${targetWidth}px`,
        left: `${startPos.value.x - targetWidth / 2}px`,
        top: `${startPos.value.y - targetHeight / 2}px`,
        opacity: '0',
        transform: 'scale(0.3)',
        transition: 'none'
      }
    } else {
      dialogStyle.value = {
        width: `${targetWidth}px`,
        left: `${targetLeft}px`,
        top: `${targetTop}px`,
        opacity: '1',
        transform: 'scale(1)',
        transition: 'none'
      }
    }
    
    await nextTick()
    
    dialogStyle.value = {
      width: `${targetWidth}px`,
      left: `${targetLeft}px`,
      top: `${targetTop}px`,
      opacity: '1',
      transform: 'scale(1)',
      transition: 'all 0.4s cubic-bezier(0.34, 1.56, 0.64, 1)'
    }
  } else {
    isAnimating.value = false
  }
})

const loading = ref(false)
const saving = ref(false)
const templates = ref([])
const userConfigs = ref([])
const previewTemplate = ref(null)
const expandedTemplateIds = ref(new Set())

const draggedTemplate = ref(null)
const dragSource = ref(null)
const dragOverIndex = ref(-1)

const formatTitle = (title) => {
  if (!title) return ''
  return title
    .replace(/^#+\s+(.+)$/gm, '<span class="md-heading">$1</span>')
}

const formatContent = (content) => {
  if (!content) return ''
  return content
.replace(
      /^#\s+(.+)$/gm,
      '<h1 style="font-size: 18px; font-weight: 600; color: #1a1a2e; margin: 8px 0 6px 0;">$1</h1>'
    )
    .replace(
      /^##\s+(.+)$/gm,
      '<h2 style="font-size: 16px; font-weight: 600; color: #1a1a2e; margin: 6px 0 4px 0;">$1</h2>'
    )
    .replace(
      /^###\s+(.+)$/gm,
      '<h3 style="font-size: 14px; font-weight: 600; color: #1a1a2e; margin: 4px 0 2px 0;">$1</h3>'
    )
    .replace(
      /^####\s+(.+)$/gm,
      '<h4 style="font-size: 13px; font-weight: 600; color: #1a1a2e; margin: 4px 0 2px 0;">$1</h3>'
    )
    .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
    .replace(/^(\d+\.\s)/gm, '<span class="list-number">$1</span>')
    .replace(/\n/g, '<br>')
}

const isTemplateEnabled = (templateId) => {
  return userConfigs.value.some(config => config.template_id === templateId && config.is_enabled)
}

const isAllSelected = computed(() => {
  return templates.value.length > 0 && templates.value.every(t => isTemplateEnabled(t.id))
})

const activeTemplates = computed(() => {
  const sortedConfigs = [...userConfigs.value].sort((a, b) => a.sort_order - b.sort_order)
  return sortedConfigs
    .filter(config => config.is_enabled)
    .map(config => {
      const template = templates.value.find(t => t.id === config.template_id)
      return template || null
    })
    .filter(Boolean)
})

watch(dialogVisible, async (newVal) => {
  if (newVal) {
    await loadData()
  }
})

const loadData = async () => {
  loading.value = true
  try {
    const token = localStorage.getItem('token')
    const templatesRes = await axios.get('/summary-prompts/templates', {
      headers: { Authorization: `Bearer ${token}` }
    })
    templates.value = templatesRes.data

    const configsRes = await axios.get('/summary-prompts/my-configs', {
      headers: { Authorization: `Bearer ${token}` }
    })
    userConfigs.value = configsRes.data
  } catch (error) {
    console.error('加载数据失败:', error)
    ElMessage.error('加载数据失败')
  } finally {
    loading.value = false
  }
}

const handleDragStart = (event, template, source) => {
  draggedTemplate.value = template
  dragSource.value = source
  event.dataTransfer.effectAllowed = 'move'
  event.dataTransfer.setData('text/plain', template.id)
  event.target.classList.add('dragging')
}

const handleDragEnd = (event) => {
  draggedTemplate.value = null
  dragSource.value = null
  dragOverIndex.value = -1
  event.target.classList.remove('dragging')
}

const handleDragOver = (event, index) => {
  if (dragSource.value === 'active') {
    dragOverIndex.value = index
  }
}

const handleDrop = (event, index) => {
  event.preventDefault()
  if (!draggedTemplate.value || dragSource.value !== 'active') return

  const currentIndex = activeTemplates.value.findIndex(t => t.id === draggedTemplate.value.id)
  if (currentIndex !== -1 && currentIndex !== index) {
    moveConfig(currentIndex, index)
  }

  draggedTemplate.value = null
  dragSource.value = null
  dragOverIndex.value = -1
}

const moveConfig = (fromIndex, toIndex) => {
  const sortedConfigs = [...userConfigs.value].filter(c => c.is_enabled).sort((a, b) => a.sort_order - b.sort_order)
  const config = sortedConfigs[fromIndex]
  sortedConfigs.splice(fromIndex, 1)
  sortedConfigs.splice(toIndex, 0, config)
  sortedConfigs.forEach((c, idx) => {
    const originalConfig = userConfigs.value.find(uc => uc.template_id === c.template_id)
    if (originalConfig) {
      originalConfig.sort_order = idx
    }
  })
}

const reorderConfigs = () => {
  const enabledConfigs = userConfigs.value.filter(c => c.is_enabled)
  enabledConfigs.sort((a, b) => a.sort_order - b.sort_order)
  enabledConfigs.forEach((config, index) => {
    config.sort_order = index
  })
}

const handleToggle = (templateId, enabled) => {
  const existingConfig = userConfigs.value.find(config => config.template_id === templateId)
  if (enabled) {
    if (!existingConfig) {
      const maxOrder = userConfigs.value.reduce((max, config) => Math.max(max, config.sort_order), -1)
      userConfigs.value.push({
        template_id: templateId,
        sort_order: maxOrder + 1,
        is_enabled: true
      })
    } else {
      existingConfig.is_enabled = true
    }
  } else {
    if (existingConfig) {
      existingConfig.is_enabled = false
      reorderConfigs()
    }
  }
}

const handleSelectAll = (checked) => {
  if (checked) {
    const maxOrder = userConfigs.value.reduce((max, config) => Math.max(max, config.sort_order), -1)
    templates.value.forEach((template, index) => {
      const existingConfig = userConfigs.value.find(config => config.template_id === template.id)
      if (!existingConfig) {
        userConfigs.value.push({
          template_id: template.id,
          sort_order: maxOrder + index + 1,
          is_enabled: true
        })
      } else {
        existingConfig.is_enabled = true
      }
    })
  } else {
    userConfigs.value.forEach(config => {
      config.is_enabled = false
    })
    reorderConfigs()
  }
}

const toggleExpand = (templateId) => {
  const newSet = new Set(expandedTemplateIds.value)
  if (newSet.has(templateId)) {
    newSet.delete(templateId)
  } else {
    newSet.add(templateId)
  }
  expandedTemplateIds.value = newSet
}

const handleSave = async () => {
  saving.value = true
  try {
    const token = localStorage.getItem('token')
    const enabledConfigs = userConfigs.value.filter(config => config.is_enabled)
    const sortedConfigs = [...enabledConfigs].sort((a, b) => a.sort_order - b.sort_order)
    sortedConfigs.forEach((config, index) => {
      config.sort_order = index
    })

    await axios.put('/summary-prompts/my-configs', {
      configs: sortedConfigs.map(config => ({
        template_id: config.template_id,
        sort_order: config.sort_order,
        is_enabled: config.is_enabled
      }))
    }, {
      headers: { Authorization: `Bearer ${token}` }
    })

    ElMessage.success('保存成功')
    emit('saved')
    
    if (startPos.value) {
      isClosing.value = true
      const targetWidth = 1100
      const targetHeight = 600
      
      dialogStyle.value = {
        width: `${targetWidth}px`,
        left: `${startPos.value.x - targetWidth / 2}px`,
        top: `${startPos.value.y - targetHeight / 2}px`,
        opacity: '0',
        transform: 'scale(0.3)',
        transition: 'all 0.2s cubic-bezier(0.55, 0.055, 0.675, 0.19)'
      }
      
      setTimeout(() => {
        dialogVisible.value = false
        isClosing.value = false
      }, 200)
    } else {
      dialogVisible.value = false
    }
  } catch (error) {
    console.error('保存失败:', error)
    ElMessage.error('保存失败，请重试')
  } finally {
    saving.value = false
  }
}

const handleClose = () => {
  previewTemplate.value = null
  expandedTemplateIds.value = new Set()
  
  if (startPos.value) {
    isClosing.value = true
    const targetWidth = 1100
    const targetHeight = 600
    
    dialogStyle.value = {
      width: `${targetWidth}px`,
      left: `${startPos.value.x - targetWidth / 2}px`,
      top: `${startPos.value.y - targetHeight / 2}px`,
      opacity: '0',
      transform: 'scale(0.3)',
      transition: 'all 0.2s cubic-bezier(0.55, 0.055, 0.675, 0.19)'
    }
    
    setTimeout(() => {
      dialogVisible.value = false
      isClosing.value = false
    }, 200)
  } else {
    dialogVisible.value = false
  }
}

defineExpose({
  loadData
})
</script>

<style scoped>
.dialog-wrapper {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 2000;
  display: flex;
  align-items: center;
  justify-content: center;
}

.dialog-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  opacity: 1;
  transition: opacity 0.3s ease;
}

.dialog-content-wrapper {
  position: absolute;
  background: white;
  border-radius: 16px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
  overflow: hidden;
}

.dialog-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 20px 24px;
  border-bottom: 1px solid #e8ecf4;
  background: #fafafa;
}

.dialog-title {
  font-size: 18px;
  font-weight: 600;
  color: #1a1a2e;
}

.close-btn {
  padding: 4px;
  color: #9ca3af;
  transition: color 0.2s;
}

.close-btn:hover {
  color: #4a89dc;
}

.dialog-body {
  padding: 16px 24px;
  max-height: 70vh;
  overflow-y: auto;
}

.dialog-fly-enter-active .dialog-overlay {
  animation: overlayFadeIn 0.2s ease-out;
}

.dialog-fly-leave-active .dialog-overlay {
  opacity: 0;
}

@keyframes overlayFadeIn {
  from {
    opacity: 0;
  }
  to {
    opacity: 1;
  }
}

.dialog-content {
  padding: 8px 0;
  max-height: 85vh;
  overflow-y: auto;
}

.two-column-layout {
  display: grid;
  grid-template-columns: 180px 1fr;
  gap: 20px;
  margin-bottom: 20px;
}

.column {
  display: flex;
  flex-direction: column;
  min-height: 300px;
  max-height: 600px;
}

.column-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 12px;
  padding-bottom: 12px;
  border-bottom: 2px solid #e8ecf4;
}

.column-icon {
  font-size: 20px;
  color: #4a89dc;
}

.available-column .column-icon {
  color: #6b7280;
}

.active-column .column-icon {
  color: #10b981;
}

.column-title {
  font-size: 14px;
  font-weight: 600;
  color: #1a2639;
}


.template-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
  overflow-y: auto;
  flex: 1;
  padding-right: 8px;
}

.template-list::-webkit-scrollbar {
  width: 6px;
}

.template-list::-webkit-scrollbar-track {
  background: #f1f1f1;
  border-radius: 3px;
}

.template-list::-webkit-scrollbar-thumb {
  background: #c1c1c1;
  border-radius: 3px;
}

.template-item {
  display: flex;
  align-items: center;
  padding: 12px;
  background: white;
  border: 1px solid #e8ecf4;
  border-radius: 10px;
  transition: all 0.2s ease;
  cursor: grab;
}

.template-item:hover {
  background: #f9fafb;
  border-color: #d1d5db;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.template-item:active {
  cursor: grabbing;
}

.template-item.dragging {
  opacity: 0.5;
  transform: scale(1.02);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.template-item.drag-over {
  border-color: #4a89dc;
  border-style: dashed;
  background: #f0f7ff;
}

.template-item-wrapper {
  display: flex;
  flex-direction: column;
}

.template-item-wrapper .template-item {
  display: flex;
  align-items: center;
}

.expand-btn {
  padding: 4px;
  color: #9ca3af;
  transition: color 0.2s;
}

.expand-btn:hover {
  color: #4a89dc;
}

.template-detail {
  background: #f9fafb;
  border: 1px solid #e8ecf4;
  border-radius: 8px;
  padding: 12px;
  margin-top: -4px;
  margin-bottom: 8px;
}

.detail-title {
  font-weight: 600;
  color: #1a1a2e;
  margin-bottom: 8px;
  font-size: 14px;
}

.detail-content {
  font-size: 13px;
  color: #374151;
  line-height: 1.6;
  white-space: pre-wrap;
  word-break: break-word;
}

.drag-handle {
  display: flex;
  align-items: center;
  color: #9ca3af;
  margin-right: 8px;
  cursor: grab;
}

.drag-handle:hover {
  color: #4a89dc;
}

.sort-indicator {
  width: 24px;
  height: 24px;
  background: linear-gradient(135deg, #4a89dc, #6c5ce7);
  color: white;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  font-weight: 600;
  margin-right: 10px;
  flex-shrink: 0;
}

.template-info {
  flex: 1;
  min-width: 0;
}

.template-name {
  font-weight: 600;
  color: #1a2639;
  font-size: 14px;
  margin-bottom: 4px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}


.template-checkbox {
  flex-shrink: 0;
}

.compact-item {
  padding: 8px 12px;
  justify-content: flex-start;
  align-items: center;
  gap: 8px;
}

.compact-item .template-name {
  flex: 1;
  font-weight: 500;
  font-size: 13px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  margin: 0;
  text-align: center;
  padding-right: 20px;
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 40px 20px;
  color: #9ca3af;
  font-size: 14px;
  text-align: center;
}

.empty-icon {
  font-size: 32px;
  margin-bottom: 8px;
  color: #d1d5db;
}

.section-title {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 16px;
  font-size: 14px;
  font-weight: 600;
  color: #1a2639;
}

.title-icon {
  color: #4a89dc;
  font-size: 18px;
}

.close-preview {
  margin-left: auto;
  padding: 4px;
}

.preview-section {
  margin-top: 20px;
  padding-top: 20px;
  border-top: 1px solid #e8ecf4;
}

.preview-content {
  background: linear-gradient(135deg, #f8f9fa, #e9ecef);
  border-radius: 10px;
  padding: 16px;
  border: 1px solid #e8ecf4;
}

.preview-label {
  font-weight: 600;
  font-size: 12px;
  color: #6c757d;
  margin-bottom: 4px;
}

.preview-value {
  font-size: 14px;
  color: #374151;
  margin-bottom: 12px;
  line-height: 1.6;
}

.preview-text {
  white-space: pre-wrap;
  word-break: break-word;
  background: white;
  padding: 12px;
  border-radius: 8px;
  border: 1px solid #e8ecf4;
}

.preview-title {
  font-weight: 600;
  color: #1a1a2e;
}

.preview-text :deep(h1) {
  font-size: 18px;
  font-weight: 600;
  color: #1a1a2e;
  margin: 8px 0 6px 0;
}

.preview-text :deep(h2) {
  font-size: 16px;
  font-weight: 600;
  color: #1a1a2e;
  margin: 6px 0 4px 0;
}

.preview-text :deep(h3) {
  font-size: 14px;
  font-weight: 600;
  color: #1a1a2e;
  margin: 4px 0 2px 0;
}

.preview-text :deep(strong) {
  color: #4a89dc;
  font-weight: 600;
}

.preview-text :deep(code) {
  background: #f1f3f5;
  padding: 2px 6px;
  border-radius: 4px;
  font-family: monospace;
  font-size: 13px;
}

.preview-text :deep(li) {
  list-style-type: disc;
  margin-left: 20px;
  line-height: 1.8;
}

.preview-text :deep(.list-number) {
  color: #4a89dc;
  font-weight: 600;
}

.dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  padding: 16px 24px;
  border-top: 1px solid #e8ecf4;
}

@media (max-width: 768px) {
  .two-column-layout {
    grid-template-columns: 1fr;
    gap: 16px;
  }

  .column {
    min-height: 200px;
    max-height: 300px;
  }

  .template-item {
    flex-wrap: wrap;
    padding: 10px;
  }

  .template-actions {
    width: 100%;
    margin-top: 8px;
    justify-content: space-between;
  }

  .summary-prompt-dialog :deep(.el-dialog) {
    width: 95% !important;
    margin: 2vh auto !important;
  }
}

@media (max-width: 480px) {
  .template-info {
    width: 100%;
  }

}
</style>
