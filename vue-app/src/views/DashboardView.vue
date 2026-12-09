<script setup>
import { computed, onMounted, ref } from 'vue'
import PageHeader from '@/components/PageHeader.vue'
import { api, asList } from '@/services/api'

const loading = ref(true)
const error = ref('')
const dash = ref(null)
const recs = ref([])

const savedCount = computed(() => dash.value?.saved ?? 0)
const stats = computed(() => {
  if (!dash.value) return []
  return [
    { icon: 'mdi-briefcase', label: 'Jobs available', value: dash.value.total.toLocaleString() },
    { icon: 'mdi-send', label: 'Jobs applied', value: dash.value.applied },
    { icon: 'mdi-bookmark', label: 'Saved jobs', value: savedCount.value },
    { icon: 'mdi-file-check', label: 'Resume score', value: `${dash.value.score}/100` },
  ]
})
const maxStatus = computed(() => Math.max(1, ...Object.values(dash.value?.status || { x: 1 })))

onMounted(async () => {
  try {
    const [dashboard, recommendations] = await Promise.all([api('/dashboard'), api('/recommendations')])
    dash.value = dashboard
    recs.value = asList(recommendations).slice(0, 3)
  } catch (err) {
    error.value = err.message
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <PageHeader title="Dashboard" />
  <v-alert v-if="error" type="error" variant="tonal" class="mb-4">{{ error }}</v-alert>
  <v-row v-if="loading">
    <v-col v-for="n in 4" :key="n" cols="12" sm="6" lg="3">
      <v-skeleton-loader type="article" />
    </v-col>
  </v-row>

  <template v-else-if="dash">
    <p class="text-body-1 text-medium-emphasis mb-6">
      Welcome back, {{ dash.name }}. Here is where your search stands.
    </p>
    <v-row>
      <v-col v-for="stat in stats" :key="stat.label" cols="12" sm="6" lg="3">
        <v-card class="pa-4 stat-card">
          <div class="stat-icon">
            <v-icon color="accent">{{ stat.icon }}</v-icon>
          </div>
          <div>
            <div class="text-h5 font-weight-bold text-secondary">{{ stat.value }}</div>
            <div class="text-body-2 text-medium-emphasis">{{ stat.label }}</div>
          </div>
        </v-card>
      </v-col>
    </v-row>

    <v-row class="mt-2">
      <v-col cols="12" md="6">
        <v-card class="pa-5 h-100">
          <h2 class="text-h6 font-weight-bold mb-3">Profile completion</h2>
          <v-progress-linear :model-value="dash.completion" color="primary" rounded height="10" />
          <p class="text-body-2 text-medium-emphasis mt-2">
            {{ dash.hint }}
          </p>
          <div class="action-row mt-4">
            <v-btn color="primary" size="small" to="/upload-resume" prepend-icon="mdi-upload">Upload resume</v-btn>
            <v-btn variant="outlined" color="primary" size="small" to="/jobs">Find jobs</v-btn>
            <v-btn variant="outlined" color="primary" size="small" to="/assistant">Write cover letter</v-btn>
          </div>
        </v-card>
      </v-col>
      <v-col cols="12" md="6">
        <v-card class="pa-5 h-100">
          <h2 class="text-h6 font-weight-bold mb-3">Application status</h2>
          <div v-for="(count, label) in dash.status" :key="label" class="mb-3">
            <div class="d-flex justify-space-between text-body-2 mb-1">
              <span>{{ label }}</span>
              <strong>{{ count }}</strong>
            </div>
            <v-progress-linear :model-value="(count / maxStatus) * 100" color="primary" rounded height="8" />
          </div>
        </v-card>
      </v-col>
    </v-row>

    <div class="section-row">
      <h2 class="text-h6 font-weight-bold">Recent recommendations</h2>
      <router-link to="/recommendations" class="section-link">See all</router-link>
    </div>
    <v-row>
      <v-col v-for="job in recs" :key="job.id" cols="12" md="4">
        <v-card :to="'/recommendations'" class="pa-4 h-100" hover>
          <v-chip size="small" color="primary" variant="flat">{{ job.match }}% match</v-chip>
          <h3 class="text-subtitle-1 font-weight-bold mt-3">{{ job.title }}</h3>
          <p class="text-body-2 text-medium-emphasis">{{ job.company }} · {{ job.location }}</p>
          <p class="font-weight-bold mt-2">{{ job.salary }}</p>
        </v-card>
      </v-col>
    </v-row>
  </template>
</template>
