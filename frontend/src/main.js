// 在全局配置文件main.js中，注册路由，否则不生效

import { createApp } from 'vue'
import './style.css'
import App from './App.vue'

// 创建对象
const app=createApp(App)

// Element Plus 全局注册
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
app.use(ElementPlus)

// 挂载路由对象，注册路由
import router from './router'
app.use(router)

// axios全局配置
import axios from 'axios'  // 导入axios包
axios.defaults.baseURL = 'http://localhost:8000/' // 服务器请求路径公共部分
axios.defaults.headers.post['Content-Type'] = 'application/json' // post请求发送json数据给服务器
axios.defaults.headers.put['Content-Type'] = 'application/json' // put请求发送json数据给服务器
app.config.globalProperties.$axios = axios // 挂载axios，使用$axios替代原生的axios


// 导航守卫：实现未登录拦截，每次跳转页面前的门卫，AKA门卫函数
router.beforeEach((to, from, next)=>{
    // to：去哪里，想要访问的页面
    // from：从哪里来，当前页面AKA跳转前的页面
    // next：是否放行处理

    if (to.meta.isLogin){
        let username=sessionStorage.getItem('username')
        let token=sessionStorage.getItem('token')

        // 如果有数据，则放行；没有数据，则拦截，回到登录页面
        if (username || token){
            next()  // 放行
        } else{
            next('/')  // 拦截，回到登录页面
        }
    } else{
        next()  // 放行
    }
})



app.mount('#app')