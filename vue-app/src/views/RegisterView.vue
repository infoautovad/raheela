<script setup>
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import AuthShell from '@/components/AuthShell.vue'
import PasswordField from '@/components/PasswordField.vue'
import { api } from '@/services/api'
import { useNotify } from '@/composables/useNotify'
import { markLoggedIn } from '@/composables/useSession'
import { validEmail, validPassword } from '@/utils/validators'

const router = useRouter()
const { toast } = useNotify()
const loading = ref(false)
const form = reactive({ name: '', email: '', password: '', confirm: '' })
const errors = reactive({ name: '', email: '', password: '', confirm: '' })

function validate() {
  errors.name = form.name.trim().length >= 2 ? '' : 'Enter your full name.'
  errors.email = validEmail(form.email) ? '' : 'Enter a valid email address.'
  errors.password = validPassword(form.password) ? '' : 'Use at least 8 characters, including a number.'
  errors.confirm = form.confirm === form.password ? '' : 'Passwords do not match.'
  return !errors.name && !errors.email && !errors.password && !errors.confirm
}

async function submit() {
  if (!validate()) return
  loading.value = true
  try {
    const res = await api('/register', {
      method: 'POST',
      body: { name: form.name, email: form.email, password: form.password, confirm: form.confirm },
    })
    await markLoggedIn(res.user)
    toast('Account created. Welcome!')
    router.push('/dashboard')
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
      <h2 class="text-h5 font-weight-bold text-secondary">Create your account</h2>
      <p class="text-body-2 text-medium-emphasis mb-4">Start optimizing your job search.</p>
      <v-text-field
        v-model="form.name"
        label="Full name"
        autocomplete="name"
        :error-messages="errors.name ? [errors.name] : []"
        @update:model-value="errors.name = ''"
      />
      <v-text-field
        v-model="form.email"
        label="Email"
        type="email"
        autocomplete="email"
        :error-messages="errors.email ? [errors.email] : []"
        @update:model-value="errors.email = ''"
      />
      <PasswordField
        v-model="form.password"
        label="Password"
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
      <v-btn type="submit" color="primary" block size="large" class="mt-2" :loading="loading">Create account</v-btn>
      <p class="text-body-2 text-medium-emphasis text-center mt-4">
        Already registered?
        <router-link to="/login" class="text-primary text-decoration-none">Log in</router-link>
      </p>
    </v-form>
  </AuthShell>
</template>
