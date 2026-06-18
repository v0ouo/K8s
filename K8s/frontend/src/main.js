import { createApp } from 'vue'
import { createPinia } from 'pinia'
import ElementPlus from 'element-plus'         // 新增這行
import 'element-plus/dist/index.css'           // 新增這行：載入預設 CSS
import App from './App.vue'
import router from './router'

const app = createApp(App)

app.use(createPinia())
app.use(router)
app.use(ElementPlus)                           // 新增這行

app.mount('#app')