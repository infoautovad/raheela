import { ref } from 'vue'
import { api, asList } from '@/services/api'

const saved = ref(new Set())

export async function loadSaved() {
  const ids = asList(await api('/saved'))
  saved.value = new Set(ids.map(Number))
}

export function clearSaved() {
  saved.value = new Set()
}

export function useSavedJobs() {
  function has(id) {
    return saved.value.has(Number(id))
  }

  async function toggle(id) {
    const result = await api('/saved', { method: 'POST', body: { job_id: Number(id) } })
    const next = new Set(saved.value)
    const key = Number(id)
    if (result.saved) next.add(key)
    else next.delete(key)
    saved.value = next
    return result.saved
  }

  return { saved, has, toggle }
}
