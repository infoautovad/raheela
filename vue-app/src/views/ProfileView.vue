<script setup>
import { computed, reactive, ref } from 'vue'
import PageHeader from '@/components/PageHeader.vue'
import { api } from '@/services/api'
import { useNotify } from '@/composables/useNotify'
import { useProfile } from '@/composables/useProfile'
import { validEmail } from '@/utils/validators'

const { toast } = useNotify()
const { profile } = useProfile()
const editing = ref(false)
const saving = ref(false)
const draft = reactive({ ...profile })

const skills = computed(() => draft.skills.split(',').map((skill) => skill.trim()).filter(Boolean))
const initial = computed(() => (draft.name.trim()[0] || 'A').toUpperCase())

async function toggleEdit() {
  if (!editing.value) {
    Object.assign(draft, profile)
    editing.value = true
    return
  }
  if (!validEmail(draft.email)) return toast('Enter a valid email address.')
  saving.value = true
  try {
    const saved = await api('/profile', { method: 'PUT', body: { ...draft } })
    Object.assign(profile, saved)
    Object.assign(draft, saved)
    editing.value = false
    toast('Profile saved')
  } catch (error) {
    toast(error.message)
  } finally {
    saving.value = false
  }
}
</script>

<template>
  <PageHeader title="My Profile" />
  <v-row>
    <v-col cols="12" md="4">
      <v-card class="pa-6 text-center">
        <v-avatar color="primary" size="90" class="mb-3">
          <span class="text-h4">{{ initial }}</span>
        </v-avatar>
        <h2 class="text-h6 font-weight-bold">{{ draft.name }}</h2>
        <p class="text-body-2 text-medium-emphasis">{{ profile.headline }}</p>
        <div class="chip-row justify-center mt-4">
          <v-chip
            v-for="skill in skills"
            :key="skill"
            size="small"
            color="primary"
            variant="tonal"
          >
            {{ skill }}
          </v-chip>
        </div>
      </v-card>
    </v-col>
    <v-col cols="12" md="8">
      <v-card class="pa-4">
        <div class="d-flex justify-space-between align-center mb-2">
          <h2 class="text-h6 font-weight-bold">Details</h2>
          <v-btn color="primary" size="small" :loading="saving" @click="toggleEdit">
            {{ editing ? 'Save profile' : 'Edit profile' }}
          </v-btn>
        </div>
        <v-text-field v-model="draft.name" label="Full name" :readonly="!editing" />
        <v-text-field v-model="draft.email" label="Email" type="email" :readonly="!editing" />
        <v-text-field v-model="draft.education" label="Education" :readonly="!editing" />
        <v-text-field v-model="draft.skills" label="Technical skills (comma separated)" :readonly="!editing" />
        <v-text-field v-model="draft.experience" label="Experience" :readonly="!editing" />
        <v-text-field v-model="draft.interests" label="Career interests" :readonly="!editing" />
      </v-card>
    </v-col>
  </v-row>
</template>
