<script setup>
import { computed, onMounted, ref } from 'vue'
import PageHeader from '@/components/PageHeader.vue'
import { api, asList } from '@/services/api'
import { useNotify } from '@/composables/useNotify'

const { toast } = useNotify()
const jobs = ref([])
const jobId = ref(null)
const tone = ref('Professional')
const tones = ['Professional', 'Friendly', 'Confident']
const generating = ref(false)
const letter = ref('')
const message = ref('')
const questions = ref([])

const jobItems = computed(() => jobs.value.map((job) => ({
  title: `${job.title} · ${job.company}`,
  value: job.id,
})))

const selected = computed(() => jobs.value.find((job) => job.id === jobId.value))

async function generate() {
  const job = selected.value
  if (!job) return
  generating.value = true
  try {
    const result = await api('/generate-cover-letter', { method: 'POST', body: { job_id: job.id, tone: tone.value } })
    letter.value = result.letter
    message.value = result.message
    questions.value = result.questions || []
  } catch (error) {
    toast(error.message)
  } finally {
    generating.value = false
  }
}

async function copy(text) {
  if (!text) return toast('Generate content first.')
  try {
    await navigator.clipboard.writeText(text)
    toast('Copied to clipboard')
  } catch {
    toast('Could not copy. Select the text and copy it manually.')
  }
}

async function track() {
  if (!jobId.value) return
  try {
    const result = await api('/applications', { method: 'POST', body: { job_id: jobId.value } })
    toast(result.already ? 'This job is already in My Applications.' : 'Application added to My Applications')
  } catch (error) {
    toast(error.message)
  }
}

onMounted(async () => {
  try {
    jobs.value = asList(await api('/jobs'))
    if (jobs.value.length) jobId.value = jobs.value[0].id
  } catch (error) {
    toast(error.message)
  }
})
</script>

<template>
  <PageHeader
    title="Application Assistant"
    subtitle="Pick a job and generate a cover letter, a message to the recruiter, and interview questions."
  />
  <v-row>
    <v-col cols="12" md="5">
      <v-card class="pa-4">
        <v-select v-model="jobId" :items="jobItems" label="Job" />
        <v-select v-model="tone" :items="tones" label="Tone" />
        <div class="d-flex flex-wrap ga-2 mb-6">
          <v-btn color="primary" prepend-icon="mdi-auto-fix" :loading="generating" @click="generate">
            Generate with AI
          </v-btn>
          <v-btn variant="outlined" color="primary" @click="track">Track application</v-btn>
        </div>
        <h2 class="text-h6 font-weight-bold mb-2">Interview preparation</h2>
        <p v-if="!questions.length" class="text-body-2 text-medium-emphasis">Questions appear after you generate.</p>
        <v-list v-else density="compact" class="bg-transparent copy-list">
          <v-list-item v-for="question in questions" :key="question">
            <v-list-item-title class="text-wrap">{{ question }}</v-list-item-title>
          </v-list-item>
        </v-list>
      </v-card>
    </v-col>
    <v-col cols="12" md="7">
      <v-card class="pa-4">
        <div class="d-flex justify-space-between align-center mb-2">
          <h2 class="text-subtitle-1 font-weight-bold">Cover letter</h2>
          <v-btn size="small" variant="outlined" color="primary" @click="copy(letter)">Copy</v-btn>
        </div>
        <v-textarea v-model="letter" rows="9" hide-details />
        <div class="d-flex justify-space-between align-center mt-4 mb-2">
          <h2 class="text-subtitle-1 font-weight-bold">Application message</h2>
          <v-btn size="small" variant="outlined" color="primary" @click="copy(message)">Copy</v-btn>
        </div>
        <v-textarea v-model="message" rows="3" hide-details />
      </v-card>
    </v-col>
  </v-row>
</template>
