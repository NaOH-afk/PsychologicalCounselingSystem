<template>
  <div class="login-page">
    <SplineBackground class="login-shader" />
<!--
1 初始时，邮箱开放，验证码锁定，
点击发送按钮后，邮箱锁定，验证码开放
使用disabled+布尔变量控制，随函数执行更改

2 点击按钮后，按钮：发送--》验证
使用v-show+布尔变量，在绑定的函数中控制

-->
    <div class="login-card">
      <!-- 登录视图 -->
      <template v-if="!isRegister">
        <div class="login-header">
          <h1 class="login-title">邮箱验证登录</h1>
          <p class="login-subtitle">输入邮箱获取验证码后即可进入</p>
        </div>

        <form action="" class="login-form" @submit.prevent>
<!-- 信息 -->
          <div class="field">
            <label class="field-label">邮箱号</label>
            <el-input
              v-model="email"
              :disabled="!isCode"
              placeholder="请输入邮箱地址"
              size="large"
              clearable
              :prefix-icon="Message"
            />
          </div>
          <div class="field">
            <label class="field-label">验证码</label>
            <el-input
              v-model="code"
              :disabled="isCode"
              placeholder="请输入验证码"
              size="large"
              clearable
              :prefix-icon="Key"
            />
          </div>
<!-- 按钮 -->
          <div class="actions">
            <el-button
              type="primary"
              native-type="button"
              size="large"
              class="action-btn"
              @click="sendEmail"
              v-show="isCode"
            >点击发送</el-button>

            <el-button
              type="success"
              native-type="button"
              size="large"
              class="action-btn"
              @click="checkCode"
              v-show="!isCode"
            >点击验证</el-button>
          </div>
        </form>

        <div class="register-row">
          <span class="register-hint">还没有账号？</span>
          <button type="button" class="register-btn" @click="showRegisterPage">立即注册</button>
        </div>
      </template>

      <!-- 注册视图（仅页面切换，无业务逻辑） -->
      <template v-else>
        <div class="login-header">
          <h1 class="login-title">用户注册</h1>
          <p class="login-subtitle">填写用户名和邮箱号完成注册</p>
        </div>

        <form action="" class="login-form" @submit.prevent>
          <div class="field">
            <label class="field-label">用户名</label>
            <el-input
              v-model="regUsername"
              placeholder="请输入用户名"
              size="large"
              clearable
              :prefix-icon="User"
            />
          </div>
          <div class="field">
            <label class="field-label">邮箱号</label>
            <el-input
              v-model="regEmail"
              placeholder="请输入邮箱"
              size="large"
              clearable
              :prefix-icon="Message"
            />
          </div>
          <div class="field">
            <label class="field-label">验证码</label>
            <el-input
              v-model="code"
              placeholder="请输入验证码"
              size="large"
              clearable
              :prefix-icon="Key"
            />
          </div>

          <div class="actions">
            <el-button
              type="primary"
              native-type="button"
              size="large"
              class="action-btn"
              @click="register"
              v-show="isShowRegister"
            >发送验证码</el-button>

            <el-button
              type="primary"
              native-type="button"
              size="large"
              class="action-btn"
              @click="checkCode"
              v-show="!isShowRegister"
            >点击验证</el-button>

          </div>
        </form>

        <div class="register-row">
          <span class="register-hint">已有账号？</span>
          <button type="button" class="register-btn" @click="backToLoginPage">返回登录</button>
        </div>
      </template>
    </div>
  </div>
</template>

<!--*********************************************-->

<script setup>
// 导入响应式数据 ref 函数 --- 用于定义变量
import {ref, getCurrentInstance} from "vue";
import {useRouter} from 'vue-router'
import {ElMessage} from 'element-plus'
import {Message, Key, User} from "@element-plus/icons-vue";
import SplineBackground from './SplineBackground.vue'

// 获取代理：当前组件实例对象——需要这个才能访问到main.js中的$axios变量
let proxy=getCurrentInstance().proxy

let isCode=ref(true)  // 控制邮箱和验证码锁定与否、按钮的显示与否
let email=ref('2929359930@qq.com')  // 接收邮箱
let code=ref('')   // 接收验证码

let router=useRouter()

// 注册页切换（仅 UI）
let isRegister=ref(false)
let isShowRegister=ref(true)
let regUsername=ref('')
let regEmail=ref('')

/*------------------------------------------------*/

// 切换注册页函数，不管
function showRegisterPage(){
  isRegister.value=true

  // 清空
  regUsername.value=''
  regEmail.value=''
  regCode.value=''
}


// 切换登录页函数，不管
function backToLoginPage(){
  isRegister.value=false
}


// 发送验证码函数
function sendEmail(){
  // 测试代码
  ElMessage.info('发送验证码')
  sessionStorage.setItem('username', 'zz')
  isCode.value=!isCode.value  // 确认发送成功后，将按钮改为验证码
  console.log(isCode.value)

  // // 获取邮箱，使用了v-model双向绑定，所以直接使用变量即可
  // let sender=email.value
  //
  // // 接下来请求服务器发送验证码到该邮箱
  // proxy.$axios({
  //   url:'users/sendEmail',  // 服务器对应接口的地址
  //   method:'get',  // 请求方式
  //   params:{  // 请求参数，要和后端的形参一致，否则后端无法接收
  //     email:sender,
  //   },
  // }).then(res=> {  // 获取请求成功返回的数据：code、msg、data
  //   // res是一个对象，有data属性，data属性中包含了code、msg、data
  //   let code=res.data.code;
  //   let msg=res.data.msg;
  //   let data=res.data.data;
  //
  //   if (code===200){
  //     isCode.value=!isCode.value  // 确认发送成功后，将按钮改为验证
  //     console.log(isCode.value)
  //     sessionStorage.setItem('username', data)  // 去后端返回用户名放在data中
  //     ElMessage.info('成功发送验证码')
  //   }
  //   else{
  //     ElMessage.error(msg)
  //   }
  // });
}

// 验证验证码，不管
function checkCode(){
  // 测试代码
  ElMessage.success("验证成功")

  // 延迟函数setTimeout(function, time)：延迟time ms，然后执行函数
  setTimeout(()=>{
    router.push('/chat')  // 路由跳转，参数为目标页面路径
  }, 1000)

  // // 控制锁定、显示与否
  // isCode.value=!isCode.value
  // console.log(isCode.value)
  // // 获取邮箱和验证码
  // let sender=email.value
  // let validCode=code.value
  //
  // // 构造实体类，用于封装请求参数传递给后端
  // let codeEntity={
  //   email:sender,
  //   code:validCode,
  // }
  //
  // proxy.$axios({
  //   url:'users/validateEmail',
  //   method:'post',
  //   data:JSON.stringify(codeEntity),  // 将实体类转换为json字符串，用于传递给后端
  // }).then(res=>{
  //   let code=res.data.code;
  //   let msg=res.data.msg;
  //   let data=res.data.data;
  //
  //   if (code===200){
  //     ElMessage.success('验证成功')
  //     setTimeout(()=>{
  //        // 方式1：不使用代理
  //        router.push('/chat')
  //     }, 1000)
  //
  //     // 方式2：验证成功后，跳转到TestOne页面
  //     // proxy.$router.push('/testOne')
  //   }
  //   else{
  //     ElMessage.error(msg)
  //   }
  // })
}


// 注册函数
function register(){
  // 控制发送按钮和验证按钮切换
  isShowRegister.value=!isShowRegister.value

  proxy.$axios({
    url:'users/register',
    method:'post',
    data:JSON.stringify({
      name: regUsername.value,
      email: regEmail.value,
    })
  }).then(res=>{
    let code=res.data.code

    if (code===200){
      ElMessage.success("注册成功！请在邮箱中查收验证码！(๑╹◡╹)ﾉ\"\"\"")
    }
    else{
      ElMessage.error("注册失败！该邮箱可能已被注册！(；´д｀)ゞ")
    }
  });
}

</script>


<!--*********************************************-->


<style scoped>
.login-page {
  position: relative;
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 24px;
  box-sizing: border-box;
  overflow: hidden;
  background: #0d0d18;
}

.login-shader {
  position: absolute;
  inset: 0;
  z-index: 0;
  pointer-events: auto;
}

.login-card {
  position: relative;
  z-index: 1;
  width: 100%;
  max-width: 420px;
  padding: 40px 36px 36px;
  border-radius: 16px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.18);
  box-shadow:
    0 1px 2px rgba(15, 23, 42, 0.04),
    0 20px 40px -16px rgba(15, 23, 42, 0.18);
  backdrop-filter: blur(10px);
}

.login-header {
  margin-bottom: 28px;
  text-align: center;
}

.login-title {
  margin: 0 0 8px;
  font-size: 1.65rem;
  font-weight: 700;
  letter-spacing: 0.02em;
  color: #ffffff;
  font-family: "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif;
}

.login-subtitle {
  margin: 0;
  font-size: 0.9rem;
  color: #64748b;
  line-height: 1.5;
}

.login-form {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.field {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.field-label {
  font-size: 0.875rem;
  font-weight: 600;
  color: #ffffff;
}

.actions {
  margin-top: 8px;
}

.action-btn {
  width: 100%;
  font-weight: 600;
  letter-spacing: 0.04em;
}

.register-row {
  margin-top: 20px;
  text-align: center;
  font-size: 0.875rem;
}

.register-hint {
  color: rgba(255, 255, 255, 0.55);
}

.register-btn {
  margin-left: 6px;
  border: none;
  background: transparent;
  color: #5eead4;
  font-size: 0.875rem;
  font-weight: 600;
  cursor: pointer;
  padding: 0;
  font-family: inherit;
}

.register-btn:hover {
  color: #99f6e4;
  text-decoration: underline;
}

.login-card :deep(.el-input__wrapper) {
  border-radius: 10px;
  box-shadow: 0 0 0 1px #e2e8f0 inset;
}

.login-card :deep(.el-input__wrapper:hover) {
  box-shadow: 0 0 0 1px #94a3b8 inset;
}

.login-card :deep(.el-input__wrapper.is-focus) {
  box-shadow: 0 0 0 1px #0e7490 inset !important;
}

.login-card :deep(.el-button--primary) {
  --el-button-bg-color: #0e7490;
  --el-button-border-color: #0e7490;
  --el-button-hover-bg-color: #0f766e;
  --el-button-hover-border-color: #0f766e;
  --el-button-active-bg-color: #155e75;
  --el-button-active-border-color: #155e75;
  border-radius: 10px;
}

.login-card :deep(.el-button--success) {
  border-radius: 10px;
}

@media (max-width: 480px) {
  .login-card {
    padding: 28px 20px 24px;
  }

  .login-title {
    font-size: 1.4rem;
  }
}
</style>
