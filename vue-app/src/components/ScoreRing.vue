<script setup>
defineProps({
  value: { type: Number, required: true },
  label: { type: String, required: true },
})
</script>

<template>
  <div class="text-center">
    <v-progress-circular :model-value="value" :size="132" :width="12" color="primary">
      <span class="text-h4 font-weight-bold text-secondary">{{ value }}</span>
    </v-progress-circular>
    <p class="text-body-2 text-medium-emphasis mt-3">{{ label }}</p>
  </div>
</template>
