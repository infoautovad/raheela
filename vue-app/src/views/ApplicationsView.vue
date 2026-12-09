<script setup>
import { computed, onMounted, ref } from 'vue'
import PageHeader from '@/components/PageHeader.vue'
import { api, asList } from '@/services/api'
import { useNotify } from '@/composables/useNotify'
import { STATUSES, STATUS_COLORS } from '@/data/nav'

const { toast } = useNotify()
const loading = ref(true)
const apps = ref([])

const history = computed(() => [...apps.value].sort((a, b) => b.date.localeCompare(a.date)))

function count(status) {
  return apps.value.filter((app) => app.status === status).length
}

async function saveStatus(app) {
  try {
    await api(`/applications/${app.id}`, { method: 'PUT', body: { status: app.status } })
    toast(`Status updated to ${app.status}`)
  } catch (error) {
    toast(error.message)
  }
}

onMounted(async () => {
  try {
    apps.value = asList(await api('/applications'))
  } catch (error) {
    toast(error.message)
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <PageHeader title="My Applications" subtitle="Update a status as you hear back. Changes save automatically." />
  <v-skeleton-loader v-if="loading" type="table" />
  <template v-else>
    <div class="chip-row mb-4">
      <v-chip
        v-for="status in STATUSES"
        :key="status"
        :color="STATUS_COLORS[status]"
        variant="tonal"
        size="small"
      >
        {{ status }}: {{ count(status) }}
      </v-chip>
    </div>
    <v-card v-if="!apps.length" class="pa-6">
      <p class="text-medium-emphasis">You have not applied to any jobs yet.</p>
      <v-btn color="primary" class="mt-4" to="/jobs">Find jobs</v-btn>
    </v-card>
    <v-card v-else>
      <v-table>
        <thead>
          <tr>
            <th>Role</th>
            <th>Company</th>
            <th>Applied</th>
            <th>Status</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="app in apps" :key="app.id">
            <td class="font-weight-bold">{{ app.title }}</td>
            <td>{{ app.company }}</td>
            <td>{{ app.date }}</td>
            <td style="min-width: 180px">
              <v-select
                v-model="app.status"
                :items="STATUSES"
                density="compact"
                hide-details
                :aria-label="`Status for ${app.title}`"
                @update:model-value="saveStatus(app)"
              />
            </td>
          </tr>
        </tbody>
      </v-table>
    </v-card>
    <v-card class="pa-5 mt-5">
      <h2 class="text-h6 font-weight-bold mb-2">Application history</h2>
      <v-list density="compact" class="bg-transparent copy-list">
        <v-list-item v-for="app in history" :key="`h-${app.id}`" prepend-icon="mdi-history">
          <v-list-item-title class="text-wrap">
            {{ app.date }}: {{ app.title }} at {{ app.company }} ({{ app.status }})
          </v-list-item-title>
        </v-list-item>
      </v-list>
    </v-card>
  </template>
</template>
