<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import PageHeader from '@/components/PageHeader.vue'
import JobCard from '@/components/JobCard.vue'
import { api, asList } from '@/services/api'
import { useNotify } from '@/composables/useNotify'
import { useSavedJobs } from '@/composables/useSavedJobs'

const { toast } = useNotify()
const { has, toggle } = useSavedJobs()
const loading = ref(true)
const jobs = ref([])
const filters = reactive({
  q: '',
  loc: '',
  sk: '',
  level: null,
  salary: null,
  type: null,
})

const levels = ['Fresher', 'Junior', 'Mid']
const salaries = [
  { title: '₹3 LPA+', value: 3 },
  { title: '₹8 LPA+', value: 8 },
  { title: '₹12 LPA+', value: 12 },
]
const types = ['Full-time', 'Part-time', 'Internship', 'Remote']

const filtered = computed(() => jobs.value.filter((job) => {
  const q = filters.q.trim().toLowerCase()
  const loc = filters.loc.trim().toLowerCase()
  const sk = filters.sk.trim().toLowerCase()
  return (!q || job.title.toLowerCase().includes(q))
    && (!loc || job.location.toLowerCase().includes(loc))
    && (!sk || job.skills.join(' ').toLowerCase().includes(sk))
    && (!filters.level || job.level.toLowerCase() === filters.level.toLowerCase())
    && (!filters.salary || job.min >= filters.salary)
    && (!filters.type || job.type.toLowerCase() === filters.type.toLowerCase())
}))

function clearFilters() {
  filters.q = ''
  filters.loc = ''
  filters.sk = ''
  filters.level = null
  filters.salary = null
  filters.type = null
}

async function onSave(id) {
  try {
    const nowSaved = await toggle(id)
    toast(nowSaved ? 'Job saved' : 'Job removed from saved')
  } catch (error) {
    toast(error.message)
  }
}

onMounted(async () => {
  try {
    jobs.value = asList(await api('/jobs'))
  } catch (error) {
    toast(error.message)
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <PageHeader title="Find Jobs" subtitle="Search by title, location or skills, then narrow with filters." />

  <v-card class="pa-4 mb-4">
    <v-form @submit.prevent>
      <v-row dense align="end">
        <v-col cols="12" sm="6" md="4">
          <v-text-field v-model="filters.q" label="Job title" placeholder="e.g. Python Developer" hide-details autocomplete="off" />
        </v-col>
        <v-col cols="12" sm="6" md="4">
          <v-text-field v-model="filters.loc" label="Location" placeholder="City or Remote" hide-details autocomplete="off" />
        </v-col>
        <v-col cols="12" sm="6" md="4">
          <v-text-field v-model="filters.sk" label="Skills" placeholder="e.g. Flask, SQL" hide-details autocomplete="off" />
        </v-col>
        <v-col cols="12" sm="6" md="4">
          <v-select v-model="filters.level" :items="levels" label="Experience" placeholder="Any level" clearable hide-details />
        </v-col>
        <v-col cols="12" sm="6" md="4">
          <v-select v-model="filters.salary" :items="salaries" label="Salary" placeholder="Any salary" clearable hide-details />
        </v-col>
        <v-col cols="12" sm="6" md="4">
          <v-select v-model="filters.type" :items="types" label="Job type" placeholder="All types" clearable hide-details />
        </v-col>
        <v-col cols="12" class="d-flex flex-wrap align-center ga-3 pt-1">
          <v-btn type="submit" color="primary" prepend-icon="mdi-magnify">Search</v-btn>
          <v-btn variant="outlined" color="primary" @click="clearFilters">Clear</v-btn>
        </v-col>
      </v-row>
    </v-form>
  </v-card>

  <v-skeleton-loader v-if="loading" type="article, article" />
  <template v-else>
    <p class="text-body-2 text-medium-emphasis mb-4">
      {{ filtered.length }} job{{ filtered.length === 1 ? '' : 's' }} found
    </p>
    <v-card v-if="!filtered.length" class="pa-6 text-medium-emphasis">
      No jobs match these filters. Try removing one.
    </v-card>
    <v-row v-else>
      <v-col v-for="job in filtered" :key="job.id" cols="12" md="6">
        <JobCard :job="job" :saved="has(job.id)" @toggle-save="onSave(job.id)" />
      </v-col>
    </v-row>
  </template>
</template>
