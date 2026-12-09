<script setup>
import ThemeToggle from '@/components/ThemeToggle.vue'
</script>

<template>
  <v-main class="auth-bg">
    <div class="auth-tools">
      <ThemeToggle />
    </div>
    <div class="auth-frame">
      <aside class="auth-aside">
        <router-link to="/" class="brand-lockup">
          <v-icon color="accent">mdi-brain</v-icon>
          CareerAI
        </router-link>
        <h2>Your next role, matched with precision.</h2>
        <p>Score your resume, see the fit, and keep every application in one calm workspace.</p>
        <ul class="auth-points">
          <li><v-icon size="18" color="accent">mdi-check</v-icon> Resume score and missing skills</li>
          <li><v-icon size="18" color="accent">mdi-check</v-icon> Jobs ranked to your profile</li>
          <li><v-icon size="18" color="accent">mdi-check</v-icon> Cover letters and status tracking</li>
        </ul>
      </aside>
      <section class="auth-panel">
        <router-link to="/" class="auth-mobile-logo">
          <v-icon color="accent">mdi-brain</v-icon>
          CareerAI
        </router-link>
        <slot />
      </section>
    </div>
  </v-main>
</template>
