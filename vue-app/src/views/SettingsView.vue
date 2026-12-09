<script setup>
import { onMounted, reactive, ref } from 'vue'
import PageHeader from '@/components/PageHeader.vue'
import PasswordField from '@/components/PasswordField.vue'
import LogoutDialog from '@/components/LogoutDialog.vue'
import { api } from '@/services/api'
import { useNotify } from '@/composables/useNotify'
import { useProfile } from '@/composables/useProfile'
import { validPassword } from '@/utils/validators'

const { toast } = useNotify()
const { profile } = useProfile()
const logoutOpen = ref(false)
const saving = ref(false)
const ready = ref(false)
const password = reactive({ current: '', next: '', again: '' })
const settings = reactive({
  alerts: true,
  status_email: true,
  digest: false,
  visible: true,
  ai_use: true,
})

const toggles = [
  { key: 'alerts', label: 'Job match alerts' },
  { key: 'status_email', label: 'Application status emails' },
  { key: 'digest', label: 'Weekly digest' },
]

const privacy = [
  { key: 'visible', label: 'Profile visible to recruiters' },
  { key: 'ai_use', label: 'Allow AI to use my resume for matching' },
]

async function updatePassword() {
  if (!password.current) return toast('Enter your current password.')
  if (!validPassword(password.next)) return toast('New password needs 8+ characters and a number.')
  if (password.next !== password.again) return toast('New passwords do not match.')
  saving.value = true
  try {
    await api('/change-password', { method: 'POST', body: { current: password.current, next: password.next } })
    password.current = ''
    password.next = ''
    password.again = ''
    toast('Password updated')
  } catch (error) {
    toast(error.message)
  } finally {
    saving.value = false
  }
}

async function onToggle(key, label) {
  if (!ready.value) return
  try {
    await api('/settings', { method: 'PUT', body: { [key]: settings[key] } })
    toast(`${label}: ${settings[key] ? 'on' : 'off'}`)
  } catch (error) {
    settings[key] = !settings[key]
    toast(error.message)
  }
}

onMounted(async () => {
  try {
    Object.assign(settings, await api('/settings'))
  } catch (error) {
    toast(error.message)
  } finally {
    ready.value = true
  }
})
</script>

<template>
  <PageHeader title="Settings" />
  <v-row>
    <v-col cols="12" md="6">
      <v-card class="pa-4">
        <h2 class="text-h6 font-weight-bold mb-3">Account</h2>
        <v-text-field :model-value="profile.email" label="Email" readonly />
        <h2 class="text-h6 font-weight-bold mt-4 mb-3">Change password</h2>
        <v-form @submit.prevent="updatePassword">
          <PasswordField v-model="password.current" label="Current password" autocomplete="current-password" />
          <PasswordField v-model="password.next" label="New password" autocomplete="new-password" />
          <PasswordField v-model="password.again" label="Confirm new password" autocomplete="new-password" />
          <v-btn type="submit" color="primary" :loading="saving">Update password</v-btn>
        </v-form>
      </v-card>
    </v-col>
    <v-col cols="12" md="6">
      <v-card class="pa-4">
        <h2 class="text-h6 font-weight-bold mb-2">Notifications</h2>
        <v-switch
          v-for="item in toggles"
          :key="item.key"
          v-model="settings[item.key]"
          :label="item.label"
          class="setting-switch"
          color="primary"
          hide-details
          inset
          density="compact"
          @update:model-value="onToggle(item.key, item.label)"
        />
      </v-card>
      <v-card class="pa-4 mt-4">
        <h2 class="text-h6 font-weight-bold mb-2">Privacy</h2>
        <v-switch
          v-for="item in privacy"
          :key="item.key"
          v-model="settings[item.key]"
          :label="item.label"
          class="setting-switch"
          color="primary"
          hide-details
          inset
          density="compact"
          @update:model-value="onToggle(item.key, item.label)"
        />
        <v-btn class="mt-4" variant="outlined" color="primary" @click="logoutOpen = true">Logout</v-btn>
      </v-card>
    </v-col>
  </v-row>
  <LogoutDialog v-model="logoutOpen" />
</template>
