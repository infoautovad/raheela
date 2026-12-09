<script setup>
defineProps({
  title: { type: String, required: true },
  subtitle: { type: String, default: '' },
})
</script>

<template>
  <header class="page-head">
    <h1>{{ title }}</h1>
    <span class="page-rule" />
    <p v-if="subtitle">{{ subtitle }}</p>
  </header>
</template>
