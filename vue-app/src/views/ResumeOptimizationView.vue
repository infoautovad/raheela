<script setup>
import { computed, onMounted, ref } from 'vue'
import PageHeader from '@/components/PageHeader.vue'
import ScoreRing from '@/components/ScoreRing.vue'
import { api } from '@/services/api'
import { useNotify } from '@/composables/useNotify'

const { toast } = useNotify()
const loading = ref(true)
const matching = ref(false)
const error = ref('')
const resume = ref(null)
const jd = ref('')
const before = ref('')
const after = ref('')

const suggestions = computed(() => {
  if (!resume.value) return []
  return [
    ...(resume.value.keywords || []).map((text) => ({ text, icon: 'mdi-key' })),
    ...(resume.value.grammar || []).map((text) => ({ text, icon: 'mdi-spellcheck' })),
  ]
})

function applyResult(next) {
  resume.value = next
  before.value = next.before || ''
  after.value = next.after || ''
}

async function checkMatch() {
  if (!jd.value.trim()) return toast('Paste a job description first.')
  matching.value = true
  try {
    const next = await api('/optimize-resume', { method: 'POST', body: { job_description: jd.value.trim() } })
    applyResult({ ...resume.value, ...next })
    toast('Match score updated')
  } catch (err) {
    toast(err.message)
  } finally {
    matching.value = false
  }
}

function download() {
  const blob = new Blob([after.value], { type: 'text/plain' })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = 'optimized_resume.txt'
  link.click()
  URL.revokeObjectURL(url)
  toast('Optimized resume downloaded')
}

onMounted(async () => {
  try {
    applyResult(await api('/optimize-resume', { method: 'POST', body: {} }))
  } catch (err) {
    error.value = err.message
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <PageHeader
    title="Resume Optimization"
    subtitle="Compare your current wording with the AI rewrite. Paste a job description to check your match."
  />
  <v-skeleton-loader v-if="loading" type="article" />
  <v-alert v-else-if="error" type="info" variant="tonal">
    {{ error }}
    <div class="mt-3">
      <v-btn color="primary" to="/upload-resume">Upload resume</v-btn>
    </div>
  </v-alert>
  <template v-else-if="resume">
    <v-row>
      <v-col cols="12" md="6">
        <v-card class="pa-6 score-pair h-100">
          <ScoreRing :value="resume.ats" label="ATS compatibility" />
          <ScoreRing :value="resume.jd" label="Job description match" />
        </v-card>
      </v-col>
      <v-col cols="12" md="6">
        <v-card class="pa-4 h-100">
          <v-textarea v-model="jd" label="Job description" rows="3" placeholder="Paste the job description here" />
          <v-btn color="primary" size="small" :loading="matching" @click="checkMatch">Check match</v-btn>
        </v-card>
      </v-col>
    </v-row>
    <v-row class="mt-1">
      <v-col cols="12" md="6">
        <v-card class="pa-4 h-100">
          <h2 class="text-h6 font-weight-bold mb-3">Before</h2>
          <v-textarea v-model="before" readonly rows="8" hide-details />
        </v-card>
      </v-col>
      <v-col cols="12" md="6">
        <v-card class="pa-4 h-100">
          <h2 class="text-h6 font-weight-bold mb-3">After (AI improved)</h2>
          <v-textarea v-model="after" rows="8" hide-details />
        </v-card>
      </v-col>
    </v-row>
    <v-card class="pa-5 mt-4">
      <h2 class="text-h6 font-weight-bold mb-2">Keyword and grammar suggestions</h2>
      <v-list density="compact" class="bg-transparent">
        <v-list-item v-for="(item, index) in suggestions" :key="index">
          <template #prepend>
            <v-icon color="primary" :icon="item.icon" />
          </template>
          <v-list-item-title class="text-wrap">{{ item.text }}</v-list-item-title>
        </v-list-item>
      </v-list>
      <v-btn color="primary" prepend-icon="mdi-download" @click="download">Download optimized resume</v-btn>
    </v-card>
  </template>
</template>
