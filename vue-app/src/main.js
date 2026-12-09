import { createApp } from 'vue'
import App from './App.vue'
import router from './router'
import vuetify from './plugins/vuetify'
import { applyThemeClass, readTheme } from './utils/themeMode'
import '@mdi/font/css/materialdesignicons.css'
import 'vuetify/styles'
import './styles/main.css'

applyThemeClass(readTheme())

createApp(App).use(router).use(vuetify).mount('#app')
