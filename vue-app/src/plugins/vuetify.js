import { createVuetify } from 'vuetify'
import * as components from 'vuetify/components'
import * as directives from 'vuetify/directives'
import { readTheme } from '@/utils/themeMode'

export default createVuetify({
  components,
  directives,
  theme: {
    defaultTheme: readTheme() === 'light' ? 'careeraiLight' : 'careerai',
    themes: {
      careerai: {
        dark: true,
        colors: {
          primary: '#8B7CFF',
          secondary: '#F4F7FF',
          accent: '#5EEAD4',
          lilac: '#2A2158',
          background: '#070A12',
          surface: '#12182B',
          'surface-bright': '#1A2238',
          'surface-light': '#24304A',
          'surface-variant': '#1A2238',
          error: '#FF6B8A',
          success: '#3DDC97',
          warning: '#F6C36B',
          info: '#7EB6FF',
          'on-primary': '#FFFFFF',
          'on-secondary': '#0B1020',
          'on-background': '#E8EDF8',
          'on-surface': '#E8EDF8',
          'on-lilac': '#C4B5FD',
        },
      },
      careeraiLight: {
        dark: false,
        colors: {
          primary: '#6D5EFC',
          secondary: '#141A2E',
          accent: '#0C8F7C',
          lilac: '#EFE9FE',
          background: '#F5F7FC',
          surface: '#FFFFFF',
          'surface-bright': '#FFFFFF',
          'surface-light': '#EEF1F8',
          'surface-variant': '#EEF1F8',
          error: '#DC2626',
          success: '#059669',
          warning: '#D97706',
          info: '#2563EB',
          'on-primary': '#FFFFFF',
          'on-secondary': '#FFFFFF',
          'on-background': '#141A2E',
          'on-surface': '#141A2E',
          'on-lilac': '#6D5EFC',
        },
      },
    },
  },
  defaults: {
    VBtn: { rounded: 'pill', elevation: 0, class: 'text-none' },
    VCard: { rounded: 'xl', elevation: 0 },
    VTextField: { variant: 'outlined', density: 'comfortable', color: 'primary' },
    VTextarea: { variant: 'outlined', density: 'comfortable', color: 'primary' },
    VSelect: { variant: 'outlined', density: 'comfortable', color: 'primary' },
    VChip: { rounded: 'pill' },
    VNavigationDrawer: { elevation: 0 },
    VAppBar: { elevation: 0, flat: true },
  },
})
