import { nextTick, ref } from 'vue'

const message = ref('')
const show = ref(false)

export function useNotify() {
  async function toast(msg) {
    message.value = msg
    show.value = false
    await nextTick()
    show.value = true
  }
  return { message, show, toast }
}
