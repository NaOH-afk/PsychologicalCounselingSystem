// 路由配置文件

import {createRouter, createWebHistory} from 'vue-router';

// 定义路由配置对象——数组
const routes=[
    {
        path:'/testOne',
        component:()=>import('../components/TestOne.vue')
    },
    {
        path:'/testTwo',
        component:()=>import('../components/TestTwo.vue')
    },

    {
        path:'/login',
        component:()=>import('../components/Login.vue')
    },
    {
        path:'/LoginTest',
        component:()=>import('../components/LoginTest.vue')
    },
    {
        path:'/chat',
        meta:{
            isLogin:true  // 需要登录
        },
        component:()=>import('../components/Chat.vue')
    },
    {
        path:'',  // 默认路由
        component:()=>import('../components/LoginTest1.vue')
    },
]


// 设置路由模式为history模式——默认hash模式，访问路径中有#号，不干净
const router =createRouter({
    history: createWebHistory(),
    routes
})

// 导出路由实例
export default router
