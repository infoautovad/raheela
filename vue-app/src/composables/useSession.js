import { api } from '@/services/api'
import { resetProfile, setProfile } from '@/composables/useProfile'
import { clearSaved, loadSaved } from '@/composables/useSavedJobs'

let user = null
let loaded = false

export function currentUser() {
  return user
}

export function sessionLoaded() {
  return loaded
}

export async function refreshSession() {
  try {
    user = await api('/me')
    setProfile(user)
    await loadSaved()
  } catch {
    user = null
    resetProfile()
    clearSaved()
  }
  loaded = true
  return user
}

export async function markLoggedIn(nextUser) {
  user = nextUser
  setProfile(nextUser)
  loaded = true
  try {
    await loadSaved()
  } catch {
    clearSaved()
  }
}

export function markLoggedOut() {
  user = null
  resetProfile()
  clearSaved()
  loaded = true
}
