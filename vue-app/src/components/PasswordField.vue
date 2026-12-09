<script setup>
import { ref } from 'vue'

defineProps({
  label: { type: String, required: true },
  error: { type: String, default: '' },
  autocomplete: { type: String, default: 'current-password' },
})

const model = defineModel({ type: String, default: '' })
const show = ref(false)
</script>

<template>
  <v-text-field
    v-model="model"
    :label="label"
    :type="show ? 'text' : 'password'"
    :autocomplete="autocomplete"
    :error-messages="error ? [error] : []"
    :append-inner-icon="show ? 'mdi-eye-off' : 'mdi-eye'"
    @click:append-inner="show = !show"
  />
</template>
