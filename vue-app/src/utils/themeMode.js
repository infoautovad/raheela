export const THEME_KEY = 'careerai-theme'

export function readTheme() {
  try {
    return localStorage.getItem(THEME_KEY) === 'light' ? 'light' : 'dark'
  } catch {
    return 'dark'
  }
}

export function applyThemeClass(mode) {
  const light = mode === 'light'
  document.documentElement.classList.toggle('theme-light', light)
  document.documentElement.classList.toggle('theme-dark', !light)
  document.documentElement.style.colorScheme = light ? 'light' : 'dark'
  const meta = document.querySelector('meta[name="theme-color"]')
  if (meta) meta.setAttribute('content', light ? '#F5F7FC' : '#070A12')
}
