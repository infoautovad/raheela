<script setup>
import { onMounted, ref } from 'vue'
import PageHeader from '@/components/PageHeader.vue'
import ScoreRing from '@/components/ScoreRing.vue'
import { api } from '@/services/api'

const loading = ref(true)
const error = ref('')
const resume = ref(null)

const sections = [
  { key: 'strengths', title: 'Strengths', icon: 'mdi-check-circle', color: 'success' },
  { key: 'weaknesses', title: 'Weaknesses', icon: 'mdi-alert-circle', color: 'warning' },
  { key: 'tips', title: 'Improvement suggestions', icon: 'mdi-lightbulb-outline', color: 'primary' },
]

onMounted(async () => {
  try {
    resume.value = await api('/analyze-resume', { method: 'POST', body: {} })
  } catch (err) {
    error.value = err.message
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <PageHeader
    title="Resume Analysis"
    subtitle="Your parsed resume, scored and checked against current job requirements."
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
      <v-col cols="12" md="4">
        <v-card class="pa-6 h-100 d-flex align-center justify-center">
          <ScoreRing :value="resume.score" label="Resume score out of 100" />
        </v-card>
      </v-col>
      <v-col cols="12" md="4">
        <v-card class="pa-5 h-100">
          <h2 class="text-h6 font-weight-bold mb-2">Skills found</h2>
          <div class="chip-row">
          <v-chip
            v-for="skill in resume.skills"
            :key="skill"
            size="small"
            color="primary"
            variant="tonal"
            class="mr-1 mb-1"
          >
            {{ skill }}
          </v-chip>
          </div>
          <h2 class="text-h6 font-weight-bold mt-4 mb-2">Missing skills</h2>
          <div class="chip-row">
          <v-chip
            v-for="skill in resume.missing"
            :key="skill"
            size="small"
            color="error"
            variant="tonal"
            class="mr-1 mb-1"
          >
            {{ skill }}
          </v-chip>
          </div>
        </v-card>
      </v-col>
      <v-col cols="12" md="4">
        <v-card class="pa-5 h-100">
          <h2 class="text-h6 font-weight-bold mb-2">Qualification</h2>
          <p>{{ resume.education }}</p>
        </v-card>
      </v-col>
    </v-row>
    <v-row class="mt-1">
      <v-col v-for="section in sections" :key="section.key" cols="12" md="4">
        <v-card class="pa-5 h-100">
          <h2 class="text-h6 font-weight-bold mb-2">{{ section.title }}</h2>
          <v-list density="compact" class="bg-transparent copy-list">
            <v-list-item v-for="item in resume[section.key]" :key="item">
              <template #prepend>
                <v-icon :color="section.color" :icon="section.icon" />
              </template>
              <v-list-item-title class="text-wrap">{{ item }}</v-list-item-title>
            </v-list-item>
          </v-list>
        </v-card>
      </v-col>
    </v-row>
    <v-btn color="primary" class="mt-6" to="/resume-optimization">Optimize this resume</v-btn>
  </template>
</template>
