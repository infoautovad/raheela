<script setup>
import { onBeforeUnmount, ref } from 'vue'
import PageHeader from '@/components/PageHeader.vue'
import { api } from '@/services/api'
import { useNotify } from '@/composables/useNotify'

const { toast } = useNotify()
const fileInput = ref(null)
const file = ref(null)
const over = ref(false)
const previewUrl = ref('')
const uploading = ref(false)
const parsed = ref(null)

const isPdf = () => file.value && /\.pdf$/i.test(file.value.name)

function take(next) {
  if (!next) return
  if (!/\.(pdf|docx)$/i.test(next.name)) return toast('Only PDF and DOCX files are supported.')
  if (next.size > 5 * 1024 * 1024) return toast('File is larger than 5 MB.')
  if (previewUrl.value) URL.revokeObjectURL(previewUrl.value)
  file.value = next
  parsed.value = null
  previewUrl.value = /\.pdf$/i.test(next.name) ? URL.createObjectURL(next) : ''
}

function onPick(event) {
  take(event.target.files?.[0])
}

function onDrop(event) {
  over.value = false
  take(event.dataTransfer?.files?.[0])
}

async function upload() {
  if (!file.value) return
  const body = new FormData()
  body.append('resume', file.value)
  uploading.value = true
  try {
    await api('/upload-resume', { method: 'POST', body })
    parsed.value = await api('/analyze-resume', { method: 'POST', body: {} })
    toast('Resume parsed successfully')
  } catch (error) {
    toast(error.message)
  } finally {
    uploading.value = false
  }
}

onBeforeUnmount(() => {
  if (previewUrl.value) URL.revokeObjectURL(previewUrl.value)
})
</script>

<template>
  <PageHeader
    title="Upload Resume"
    subtitle="Upload a PDF or DOCX (up to 5 MB). We extract your skills and score your resume."
  />
  <v-row>
    <v-col cols="12" md="6">
      <div
        class="dropzone"
        :class="{ over }"
        role="button"
        tabindex="0"
        @click="fileInput.click()"
        @keydown.enter.prevent="fileInput.click()"
        @keydown.space.prevent="fileInput.click()"
        @dragover.prevent="over = true"
        @dragleave.prevent="over = false"
        @drop.prevent="onDrop"
      >
        <v-icon size="48" color="primary">mdi-cloud-upload</v-icon>
        <p class="font-weight-bold mt-3">Drag and drop your resume</p>
        <p class="text-body-2 text-medium-emphasis">or click to browse</p>
        <input ref="fileInput" type="file" accept=".pdf,.docx" hidden @change="onPick" />
      </div>
      <p v-if="file" class="text-body-2 text-medium-emphasis my-3">
        {{ file.name }} ({{ Math.round(file.size / 1024) }} KB)
      </p>
      <v-btn color="primary" class="mt-2" :disabled="!file" :loading="uploading" @click="upload">
        Upload and analyze
      </v-btn>
    </v-col>
    <v-col cols="12" md="6">
      <v-card class="pa-4" :class="{ 'preview-pane': !previewUrl }">
        <iframe
          v-if="previewUrl"
          :src="previewUrl"
          title="Resume preview"
        />
        <p v-else-if="file && !isPdf()" class="text-medium-emphasis">
          DOCX preview is not available in the browser. Your file will be parsed after upload.
        </p>
        <p v-else class="text-medium-emphasis">Your resume preview appears here.</p>
      </v-card>
      <v-card v-if="parsed" class="pa-4 mt-4">
        <h2 class="text-h6 font-weight-bold mb-2">Extracted details</h2>
        <p class="text-body-2 text-medium-emphasis mb-3">Education: {{ parsed.education }}</p>
        <v-chip
          v-for="skill in parsed.skills || []"
          :key="skill"
          size="small"
          color="primary"
          variant="tonal"
          class="mr-1 mb-1"
        >
          {{ skill }}
        </v-chip>
        <div class="mt-4">
          <v-btn color="primary" to="/resume-analysis">View full analysis</v-btn>
        </div>
      </v-card>
    </v-col>
  </v-row>
</template>
