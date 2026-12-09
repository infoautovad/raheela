<script setup>
import { reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import AuthShell from '@/components/AuthShell.vue'
import PasswordField from '@/components/PasswordField.vue'
import { api } from '@/services/api'
import { useNotify } from '@/composables/useNotify'
import { validPassword } from '@/utils/validators'

const route = useRoute()
const router = useRouter()
const { toast } = useNotify()
const loading = ref(false)
const form = reactive({ password: '', confirm: '' })
const errors = reactive({ password: '', confirm: '' })

function validate() {
  errors.password = validPassword(form.password) ? '' : 'Use at least 8 characters, including a number.'
  errors.confirm = form.confirm === form.password ? '' : 'Passwords do not match.'
  return !errors.password && !errors.confirm
}

async function submit() {
  if (!route.query.token) return toast('This reset link is missing a token.')
  if (!validate()) return
  loading.value = true
  try {
    await api('/reset-password', {
      method: 'POST',
      body: { token: route.query.token, password: form.password },
    })
    toast('Password updated. Log in with the new password.')
    router.push('/login')
  } catch (error) {
    toast(error.message)
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <AuthShell>
    <v-form @submit.prevent="submit">
      <h2 class="text-h5 font-weight-bold text-secondary">Choose a new password</h2>
      <p class="text-body-2 text-medium-emphasis mb-4">Use at least 8 characters, including a number.</p>
      <PasswordField
        v-model="form.password"
        label="New password"
        autocomplete="new-password"
        :error="errors.password"
        @update:model-value="errors.password = ''"
      />
      <PasswordField
        v-model="form.confirm"
        label="Confirm password"
        autocomplete="new-password"
        :error="errors.confirm"
        @update:model-value="errors.confirm = ''"
      />
      <v-btn type="submit" color="primary" block size="large" class="mt-2" :loading="loading">Update password</v-btn>
      <p class="text-center mt-4">
        <router-link to="/login" class="text-primary text-decoration-none">Back to log in</router-link>
      </p>
    </v-form>
  </AuthShell>
</template>
