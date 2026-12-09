import { computed } from 'vue'
import { useTheme } from 'vuetify'
import { THEME_KEY, applyThemeClass } from '@/utils/themeMode'

export function useThemeMode() {
  const theme = useTheme()
  const isDark = computed(() => theme.global.current.value.dark)

  function setMode(mode) {
    const next = mode === 'light' ? 'light' : 'dark'
    theme.global.name.value = next === 'light' ? 'careeraiLight' : 'careerai'
    try {
      localStorage.setItem(THEME_KEY, next)
    } catch {
      // The visual theme still updates when storage is blocked.
    }
    applyThemeClass(next)
  }

  function toggleTheme() {
    setMode(isDark.value ? 'light' : 'dark')
  }

  return { isDark, setMode, toggleTheme }
}
