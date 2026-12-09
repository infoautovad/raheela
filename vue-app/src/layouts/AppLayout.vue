<script setup>
import { ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { useDisplay } from 'vuetify'
import { NAV } from '@/data/nav'
import { useNotify } from '@/composables/useNotify'
import { useProfile } from '@/composables/useProfile'
import LogoutDialog from '@/components/LogoutDialog.vue'
import ThemeToggle from '@/components/ThemeToggle.vue'

const route = useRoute()
const { mdAndUp } = useDisplay()
const { toast } = useNotify()
const { initial } = useProfile()
const drawer = ref(false)
const logoutOpen = ref(false)

watch(mdAndUp, (wide) => {
  drawer.value = wide
}, { immediate: true })

watch(() => route.path, () => {
  if (!mdAndUp.value) drawer.value = false
})
</script>

<template>
  <v-navigation-drawer v-model="drawer" :temporary="!mdAndUp" class="shell-drawer" width="272">
    <div class="d-flex flex-column fill-height">
      <router-link to="/dashboard" class="logo">
        <v-icon color="accent" class="mr-2">mdi-brain</v-icon>
        CareerAI
      </router-link>
      <v-list nav density="compact" bg-color="transparent" class="app-nav px-3 flex-grow-1">
        <v-list-item
          v-for="item in NAV"
          :key="item.to"
          :to="item.to"
          :prepend-icon="item.icon"
          :title="item.title"
          rounded="lg"
        />
      </v-list>
      <v-divider class="mx-4 border-opacity-25" />
      <v-list nav density="compact" bg-color="transparent" class="app-nav px-3 pb-3">
        <v-list-item prepend-icon="mdi-logout" title="Logout" rounded="lg" @click="logoutOpen = true" />
      </v-list>
    </div>
  </v-navigation-drawer>

  <v-app-bar class="shell-bar" height="64">
    <v-app-bar-nav-icon v-if="!mdAndUp" aria-label="Open menu" @click="drawer = !drawer" />
    <v-spacer />
    <ThemeToggle />
    <v-btn
      icon="mdi-bell-outline"
      variant="text"
      aria-label="Notifications"
      @click="toast('3 new updates: 1 shortlist, 2 new job matches')"
    />
    <v-btn icon variant="text" to="/profile" aria-label="Profile" class="mr-1">
      <v-avatar color="primary" size="36">{{ initial }}</v-avatar>
    </v-btn>
  </v-app-bar>

  <v-main>
    <v-container class="page-shell" fluid>
      <slot />
    </v-container>
  </v-main>

  <LogoutDialog v-model="logoutOpen" />
</template>
