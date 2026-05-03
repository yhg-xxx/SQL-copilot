<template>
  <RouterView />
  <SummaryPromptDialog
    v-model="templateDialogVisible"
    @saved="handleTemplateSaved"
  />
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import SummaryPromptDialog from './components/SummaryPromptDialog.vue'

const templateDialogVisible = ref(false)

const handleTemplateSaved = () => {
  window.dispatchEvent(new CustomEvent('template-settings-updated'))
}

const openTemplateDialog = () => {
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
