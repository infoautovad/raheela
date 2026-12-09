<script setup>
import { ref } from 'vue'
import { api } from '@/services/api'
import { useNotify } from '@/composables/useNotify'

const props = defineProps({
  job: { type: Object, required: true },
  saved: { type: Boolean, default: false },
  showMatch: { type: Boolean, default: false },
})

const emit = defineEmits(['toggle-save'])
const { toast } = useNotify()
const applied = ref(Boolean(props.job.applied))
const applying = ref(false)

async function apply() {
  applying.value = true
  try {
    const result = await api('/applications', { method: 'POST', body: { job_id: props.job.id } })
    applied.value = true
    toast(result.already
      ? 'This job is already in My Applications.'
      : 'Application submitted. Track it in My Applications.')
  } catch (error) {
    toast(error.message)
  } finally {
    applying.value = false
  }
}
</script>

<template>
  <v-card class="pa-4 h-100 d-flex flex-column" hover>
    <div class="d-flex justify-space-between align-center">
      <v-chip size="small" color="primary" variant="tonal">{{ job.type }}</v-chip>
      <v-btn
        :icon="saved ? 'mdi-bookmark' : 'mdi-bookmark-outline'"
        variant="text"
        :color="saved ? 'primary' : undefined"
        :aria-label="saved ? 'Remove saved job' : 'Save job'"
        @click="emit('toggle-save')"
      />
    </div>
    <h3 class="text-subtitle-1 font-weight-bold mt-3 mb-0">{{ job.title }}</h3>
    <p class="job-line">
      <span>{{ job.company }}</span>
      <span class="job-sep" aria-hidden="true" />
      <span class="job-place">
        <v-icon size="14" icon="mdi-map-marker" />
        {{ job.location }}
      </span>
    </p>
    <p class="font-weight-bold my-2">{{ job.salary }}</p>
    <div class="chip-row mt-3">
      <v-chip
        v-for="skill in job.skills"
        :key="skill"
        size="small"
        color="primary"
        variant="tonal"
        class="mr-1 mb-1"
      >
        {{ skill }}
      </v-chip>
    </div>
    <template v-if="showMatch">
      <v-progress-linear :model-value="job.match" color="primary" rounded height="8" class="mt-3" />
      <p class="text-caption text-medium-emphasis mt-1">{{ job.match }}% match with your profile</p>
    </template>
    <div class="d-flex justify-space-between align-center mt-auto pt-4">
      <span class="text-body-2 text-medium-emphasis">{{ job.level }}</span>
      <v-btn size="small" color="primary" :disabled="applied" :loading="applying" @click="apply">
        {{ applied ? 'Applied' : 'Apply now' }}
      </v-btn>
    </div>
  </v-card>
</template>
