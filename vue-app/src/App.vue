<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import AppLayout from '@/layouts/AppLayout.vue'
import { useNotify } from '@/composables/useNotify'

const route = useRoute()
const { message, show } = useNotify()
const layout = computed(() => (route.meta.layout === 'app' ? AppLayout : 'div'))
const passthrough = computed(() => route.meta.layout !== 'app')
</script>

<template>
  <v-app>
    <component :is="layout" :class="{ 'layout-passthrough': passthrough }">
      <router-view />
    </component>
    <v-snackbar v-model="show" :timeout="2800" color="primary" location="bottom end" rounded="pill">
      {{ message }}
    </v-snackbar>
  </v-app>
</template>

<style>
.layout-passthrough {
  display: contents;
}
</style>
