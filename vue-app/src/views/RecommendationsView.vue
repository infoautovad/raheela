<script setup>
import { computed, onMounted, ref } from 'vue'
import PageHeader from '@/components/PageHeader.vue'
import JobCard from '@/components/JobCard.vue'
import { api, asList } from '@/services/api'
import { useNotify } from '@/composables/useNotify'
import { useProfile } from '@/composables/useProfile'
import { useSavedJobs } from '@/composables/useSavedJobs'

const { profile } = useProfile()
const basedOn = computed(() => {
  const chips = []
  const skills = profile.skills.split(',').map((skill) => skill.trim()).filter(Boolean)
  if (skills.length) chips.push(skills.slice(0, 3).join(', '))
  if (profile.education) chips.push(profile.education)
  if (profile.experience) chips.push(profile.experience)
  if (profile.interests) chips.push(`Interested in ${profile.interests}`)
  return chips.length ? chips : ['Add skills, education, and interests on your profile']
})
const { toast } = useNotify()
const { has, toggle } = useSavedJobs()
const loading = ref(true)
const jobs = ref([])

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
    jobs.value = asList(await api('/recommendations'))
  } catch (error) {
    toast(error.message)
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <PageHeader
    title="Recommended Jobs"
    subtitle="Ranked by your resume skills, education, experience, interests and job description match."
  />
  <v-card class="pa-4 mb-6 based-on">
    <span class="font-weight-bold">Based on</span>
    <v-chip v-for="item in basedOn" :key="item" size="small" color="primary" variant="tonal">
      {{ item }}
    </v-chip>
  </v-card>
  <v-skeleton-loader v-if="loading" type="article, article" />
  <v-row v-else>
    <v-col v-for="job in jobs" :key="job.id" cols="12" md="6">
      <JobCard :job="job" show-match :saved="has(job.id)" @toggle-save="onSave(job.id)" />
    </v-col>
  </v-row>
</template>
