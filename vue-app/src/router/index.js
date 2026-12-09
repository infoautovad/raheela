import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '@/views/HomeView.vue'
import LoginView from '@/views/LoginView.vue'
import RegisterView from '@/views/RegisterView.vue'
import DashboardView from '@/views/DashboardView.vue'
import JobsView from '@/views/JobsView.vue'
import RecommendationsView from '@/views/RecommendationsView.vue'
import UploadResumeView from '@/views/UploadResumeView.vue'
import ResumeAnalysisView from '@/views/ResumeAnalysisView.vue'
import ResumeOptimizationView from '@/views/ResumeOptimizationView.vue'
import AssistantView from '@/views/AssistantView.vue'
import ApplicationsView from '@/views/ApplicationsView.vue'
import ProfileView from '@/views/ProfileView.vue'
import SettingsView from '@/views/SettingsView.vue'
import ResetPasswordView from '@/views/ResetPasswordView.vue'
import { currentUser, refreshSession, sessionLoaded } from '@/composables/useSession'

const router = createRouter({
  history: createWebHistory(),
  scrollBehavior(to) {
    if (to.hash) return { el: to.hash, behavior: 'smooth' }
    return { top: 0 }
  },
  routes: [
    { path: '/', name: 'home', component: HomeView, meta: { title: 'Find your dream job' } },
    { path: '/login', name: 'login', component: LoginView, meta: { title: 'Log in' } },
    { path: '/register', name: 'register', component: RegisterView, meta: { title: 'Create account' } },
    { path: '/reset-password', name: 'reset-password', component: ResetPasswordView, meta: { title: 'Reset password' } },
    { path: '/dashboard', name: 'dashboard', component: DashboardView, meta: { title: 'Dashboard', layout: 'app' } },
    { path: '/jobs', name: 'jobs', component: JobsView, meta: { title: 'Find Jobs', layout: 'app' } },
    { path: '/recommendations', name: 'recommendations', component: RecommendationsView, meta: { title: 'Recommended Jobs', layout: 'app' } },
    { path: '/upload-resume', name: 'upload-resume', component: UploadResumeView, meta: { title: 'Upload Resume', layout: 'app' } },
    { path: '/resume-analysis', name: 'resume-analysis', component: ResumeAnalysisView, meta: { title: 'Resume Analysis', layout: 'app' } },
    { path: '/resume-optimization', name: 'resume-optimization', component: ResumeOptimizationView, meta: { title: 'Resume Optimization', layout: 'app' } },
    { path: '/assistant', name: 'assistant', component: AssistantView, meta: { title: 'Application Assistant', layout: 'app' } },
    { path: '/applications', name: 'applications', component: ApplicationsView, meta: { title: 'My Applications', layout: 'app' } },
    { path: '/profile', name: 'profile', component: ProfileView, meta: { title: 'My Profile', layout: 'app' } },
    { path: '/settings', name: 'settings', component: SettingsView, meta: { title: 'Settings', layout: 'app' } },
    { path: '/:pathMatch(.*)*', redirect: '/' },
  ],
})

router.beforeEach(async (to) => {
  if (!sessionLoaded()) await refreshSession()
  const authed = !!currentUser()
  if (to.meta.layout === 'app' && !authed) {
    return { path: '/login', query: { redirect: to.fullPath } }
  }
  if ((to.name === 'login' || to.name === 'register') && authed) return '/dashboard'
  return true
})

router.afterEach((to) => {
  document.title = to.meta.title ? `${to.meta.title} · CareerAI` : 'CareerAI'
})

export default router
