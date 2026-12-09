import { computed, reactive } from 'vue'

const profile = reactive({
  name: '',
  email: '',
  education: '',
  skills: '',
  experience: '',
  interests: '',
  headline: 'Job seeker',
})

export function setProfile(data) {
  profile.name = data?.name || ''
  profile.email = data?.email || ''
  profile.education = data?.education || ''
  profile.skills = data?.skills || ''
  profile.experience = data?.experience || ''
  profile.interests = data?.interests || ''
  profile.headline = data?.headline || 'Job seeker'
}

export function resetProfile() {
  setProfile(null)
}

export function useProfile() {
  const initial = computed(() => (profile.name.trim()[0] || '?').toUpperCase())
  return { profile, initial }
}
