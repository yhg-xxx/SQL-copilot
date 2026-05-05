<template>
  <RouterView />
  <SummaryPromptDialog
    v-model="templateDialogVisible"
    :start-position="startPosition"
    @saved="handleTemplateSaved"
  />
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import SummaryPromptDialog from './components/SummaryPromptDialog.vue'

const templateDialogVisible = ref(false)
const startPosition = ref(null)

const handleTemplateSaved = () => {
  window.dispatchEvent(new CustomEvent('template-settings-updated'))
}

const openTemplateDialog = (event) => {
  startPosition.value = event.detail || null
  templateDialogVisible.value = true
}

onMounted(() => {
  window.addEventListener('open-template-dialog', openTemplateDialog)
})

onUnmounted(() => {
  window.removeEventListener('open-template-dialog', openTemplateDialog)
})
</script>

<style scoped></style>
