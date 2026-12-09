<script setup>
import { useRouter } from 'vue-router'
import { api } from '@/services/api'
import { markLoggedOut } from '@/composables/useSession'

const open = defineModel({ type: Boolean, default: false })
const router = useRouter()

async function confirm() {
  try {
    await api('/logout', { method: 'POST' })
  } catch {
    // The local session is cleared even if the server is unreachable.
  }
  markLoggedOut()
  open.value = false
  router.push('/')
}
</script>

<template>
  <v-dialog v-model="open" max-width="420">
    <v-card class="pa-2">
      <v-card-title class="text-h6">Log out of CareerAI?</v-card-title>
      <v-card-text>You can log back in at any time.</v-card-text>
      <v-card-actions>
        <v-spacer />
        <v-btn variant="text" @click="open = false">Cancel</v-btn>
        <v-btn color="primary" @click="confirm">Log out</v-btn>
      </v-card-actions>
    </v-card>
  </v-dialog>
</template>
