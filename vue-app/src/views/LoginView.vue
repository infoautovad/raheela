<script setup>
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import AuthShell from '@/components/AuthShell.vue'
import PasswordField from '@/components/PasswordField.vue'
import { api } from '@/services/api'
import { useNotify } from '@/composables/useNotify'
import { markLoggedIn } from '@/composables/useSession'
import { validEmail } from '@/utils/validators'

const router = useRouter()
const { toast } = useNotify()
const mode = ref('login')
const loading = ref(false)
const resetPath = ref('')
const form = reactive({ email: '', password: '' })
const errors = reactive({ email: '', password: '' })

function validateLogin() {
  errors.email = validEmail(form.email) ? '' : 'Enter a valid email address.'
  errors.password = form.password ? '' : 'Enter your password.'
  return !errors.email && !errors.password
}

function validateForgot() {
  errors.email = validEmail(form.email) ? '' : 'Enter a valid email address.'
  return !errors.email
}

function afterLogin() {
  const redirect = router.currentRoute.value.query.redirect
  if (typeof redirect === 'string' && redirect.startsWith('/') && !redirect.startsWith('//')) {
    return redirect
  }
  return '/dashboard'
}

async function submitLogin() {
  if (!validateLogin()) return
  loading.value = true
  try {
    const res = await api('/login', { method: 'POST', body: { email: form.email, password: form.password } })
    await markLoggedIn(res.user)
    toast('Welcome back!')
    router.push(afterLogin())
  } catch (error) {
    toast(error.message)
  } finally {
    loading.value = false
  }
}

async function submitForgot() {
  if (!validateForgot()) return
  loading.value = true
  resetPath.value = ''
  try {
    const res = await api('/forgot-password', { method: 'POST', body: { email: form.email } })
    resetPath.value = res.reset_path || ''
    toast('Reset link ready. This local app does not send email.')
  } catch (error) {
    toast(error.message)
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <AuthShell>
    <v-form v-if="mode === 'login'" @submit.prevent="submitLogin">
      <h2 class="text-h5 font-weight-bold text-secondary">Welcome back</h2>
      <p class="text-body-2 text-medium-emphasis mb-4">Log in to continue your search.</p>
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
        autocomplete="current-password"
        :error="errors.password"
        @update:model-value="errors.password = ''"
      />
      <v-btn variant="text" color="primary" class="px-0 mb-2" @click="mode = 'forgot'">Forgot password?</v-btn>
      <v-btn type="submit" color="primary" block size="large" :loading="loading">Log in</v-btn>
      <p class="text-body-2 text-medium-emphasis text-center mt-4">
        New here?
        <router-link to="/register" class="text-primary text-decoration-none">Create an account</router-link>
      </p>
    </v-form>

    <v-form v-else @submit.prevent="submitForgot">
      <h2 class="text-h5 font-weight-bold text-secondary">Reset your password</h2>
      <p class="text-body-2 text-medium-emphasis mb-4">Enter your email and we will send a reset link.</p>
      <v-text-field
        v-model="form.email"
        label="Email"
        type="email"
        autocomplete="email"
        :error-messages="errors.email ? [errors.email] : []"
        @update:model-value="errors.email = ''"
      />
      <v-alert v-if="resetPath" type="info" variant="tonal" class="mb-4">
        Email is not configured here. Use this link to choose a new password.
        <div class="mt-2">
          <router-link :to="resetPath" class="text-primary">Reset password</router-link>
        </div>
      </v-alert>
      <v-btn type="submit" color="primary" block size="large" :loading="loading">Send reset link</v-btn>
      <p class="text-center mt-4">
        <v-btn variant="text" color="primary" @click="mode = 'login'">Back to log in</v-btn>
      </p>
    </v-form>
  </AuthShell>
</template>
