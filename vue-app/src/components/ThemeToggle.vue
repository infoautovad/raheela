<script setup>
import { useThemeMode } from '@/composables/useThemeMode'

const { isDark, toggleTheme } = useThemeMode()
</script>

<template>
  <v-btn
    class="theme-toggle"
    variant="text"
    :aria-label="isDark ? 'Switch to light mode' : 'Switch to dark mode'"
    @click="toggleTheme"
  >
    <v-icon :icon="isDark ? 'mdi-white-balance-sunny' : 'mdi-moon-waning-crescent'" />
    <span class="theme-toggle-label">{{ isDark ? 'Light' : 'Dark' }}</span>
  </v-btn>
</template>
