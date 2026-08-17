<template>
  <div class="login-page">
<!--
1 初始时，邮箱开放，验证码锁定，
点击发送按钮后，邮箱锁定，验证码开放
使用disabled+布尔变量控制，随函数执行更改

2 点击按钮后，按钮：发送--》验证
使用v-show+布尔变量，在绑定的函数中控制

-->
    <!-- 左侧：角色区 -->
    <div class="left-section">
      <div class="logo-section">
        <div class="logo-link">
          <img src="/logo.png" alt="logo" class="logo-image" />
          <span></span>
        </div>
      </div>

      <div class="characters-section">
        <div
          class="penguin-stage"
          :class="{
            'is-typing': isTyping && penguinMood === 'peek',
            'is-peeking': isPeeking && penguinMood === 'peek',
          }"
        >
          <Transition name="penguin-swap" mode="out-in">
            <div :key="penguinMood" class="penguin-frame">
              <!-- 身体与眼睛同层变换，切换时始终一起显示，避免单独藏眼导致闪没 -->
              <div ref="penguinRef" class="penguin-inner">
                <img
                  class="penguin-body"
                  :src="activePenguin.body"
                  alt="penguin"
                  draggable="false"
                />
                <!-- 可动眼睛：按各企鹅眼窝百分比叠加（偷看对齐 LoginTest） -->
                <div
                  class="eye-socket"
                  :style="{
                    left: activePenguin.eyeLeft,
                    top: activePenguin.eyeTop,
                    width: activePenguin.eyeWidth,
                    aspectRatio: activePenguin.eyeAspect || '1',
                    transform: `translate(calc(-50% + ${eyeOffset.x}px), calc(-50% + ${eyeOffset.y}px)) scale(${eyeScale})`,
                  }"
                >
                  <img
                    class="penguin-eye"
                    :src="activePenguin.eye"
                    alt=""
                    draggable="false"
                  />
                </div>
              </div>
            </div>
          </Transition>
        </div>
      </div>

      <div class="footer-links">
        <span class="footer-link">WELCOME!</span>
      </div>

      <div class="grid-overlay"></div>
      <div class="blur-circle blur-circle-1"></div>
      <div class="blur-circle blur-circle-2"></div>
    </div>

    <!-- 右侧：表单区 -->
    <div class="right-section">
      <div class="login-card">
        <div class="mobile-logo">
          <img src="/logo.png" alt="logo" class="logo-image" />
          <span>企鹅助手</span>
        </div>

        <!-- 登录视图：邮箱验证码 -->
        <template v-if="!isRegister && authWay === 'email'">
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
                @focus="onOtherFieldFocus"
                @blur="onFieldBlur"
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
                @focus="onCodeFieldFocus"
                @blur="onFieldBlur"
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
          <div class="register-row">
            <span class="register-hint">或使用</span>
            <button type="button" class="register-btn" @click="showPwdLoginPage">用户名密码登录</button>
          </div>
        </template>

        <!-- 登录视图：用户名 + 密码（仅页面，无业务逻辑） -->
        <template v-else-if="!isRegister && authWay === 'password'">
          <div class="login-header">
            <h1 class="login-title">用户名密码登录</h1>
            <p class="login-subtitle">输入用户名和密码即可进入</p>
          </div>

          <form action="" class="login-form" @submit.prevent>
            <div class="field">
              <label class="field-label">用户名</label>
              <el-input
                v-model="pwdLoginUsername"
                placeholder="请输入用户名"
                size="large"
                clearable
                :prefix-icon="User"
                @focus="onOtherFieldFocus"
                @blur="onFieldBlur"
              />
            </div>
            <div class="field">
              <label class="field-label">密码</label>
              <el-input
                v-model="pwdLoginPassword"
                type="password"
                show-password
                placeholder="请输入密码"
                size="large"
                clearable
                :prefix-icon="Lock"
                @focus="onOtherFieldFocus"
                @blur="onFieldBlur"
              />
            </div>
            <div class="actions">
              <el-button
                type="primary"
                native-type="button"
                size="large"
                class="action-btn"
                @click="loginWithPwd"
              >登录</el-button>
            </div>
          </form>

          <div class="register-row">
            <span class="register-hint">还没有账号？</span>
            <button type="button" class="register-btn" @click="showPwdRegisterPage">立即注册</button>
          </div>
          <div class="register-row">
            <span class="register-hint">或使用</span>
            <button type="button" class="register-btn" @click="showEmailLoginPage">邮箱验证登录</button>
          </div>
        </template>

        <!-- 注册视图：用户名 + 邮箱 + 验证码（仅页面切换，无业务逻辑） -->
        <template v-else-if="isRegister && authWay === 'email'">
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
                @focus="onOtherFieldFocus"
                @blur="onFieldBlur"
              />
            </div>
            <div class="field">
              <label class="field-label">邮箱号</label>
              <el-input
                v-model="email"
                placeholder="请输入邮箱"
                size="large"
                clearable
                :prefix-icon="Message"
                @focus="onOtherFieldFocus"
                @blur="onFieldBlur"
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
                @focus="onCodeFieldFocus"
                @blur="onFieldBlur"
              />
            </div>

            <div class="actions">
              <el-button
                type="primary"
                native-type="button"
                size="large"
                class="action-btn"
                @click="registerWithEmail"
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
          <div class="register-row">
            <span class="register-hint">或使用</span>
            <button type="button" class="register-btn" @click="showPwdRegisterPage">用户名邮箱密码注册</button>
          </div>
        </template>

        <!-- 注册视图：用户名 + 邮箱 + 密码（仅页面，无业务逻辑） -->
        <template v-else>
          <div class="login-header">
            <h1 class="login-title">账号密码注册</h1>
            <p class="login-subtitle">填写用户名、邮箱和密码完成注册</p>
          </div>

          <form action="" class="login-form" @submit.prevent>
            <div class="field">
              <label class="field-label">用户名</label>
              <el-input
                v-model="pwdRegUsername"
                placeholder="请输入用户名"
                size="large"
                clearable
                :prefix-icon="User"
                @focus="onOtherFieldFocus"
                @blur="onFieldBlur"
              />
            </div>
            <div class="field">
              <label class="field-label">邮箱号</label>
              <el-input
                v-model="pwdRegEmail"
                placeholder="请输入邮箱"
                size="large"
                clearable
                :prefix-icon="Message"
                @focus="onOtherFieldFocus"
                @blur="onFieldBlur"
              />
            </div>
            <div class="field">
              <label class="field-label">密码</label>
              <el-input
                v-model="pwdRegPassword"
                type="password"
                show-password
                placeholder="请输入密码"
                size="large"
                clearable
                :prefix-icon="Lock"
                @focus="onOtherFieldFocus"
                @blur="onFieldBlur"
              />
            </div>
            <div class="actions">
              <el-button
                type="primary"
                native-type="button"
                size="large"
                class="action-btn"
                @click="registerWithPwd"
              >注册</el-button>
            </div>
          </form>

          <div class="register-row">
            <span class="register-hint">已有账号？</span>
            <button type="button" class="register-btn" @click="showPwdLoginPage">返回登录</button>
          </div>
          <div class="register-row">
            <span class="register-hint">或使用</span>
            <button type="button" class="register-btn" @click="showEmailRegisterPage">邮箱验证码注册</button>
          </div>
        </template>
      </div>
    </div>
  </div>
</template>

<!--*********************************************-->

<script setup>
// 导入响应式数据 ref 函数 --- 用于定义变量
import {ref, computed, getCurrentInstance, onMounted, onUnmounted} from "vue";
import {useRouter} from 'vue-router'
import {ElMessage} from 'element-plus'
import {Message, Key, User, Lock} from "@element-plus/icons-vue";

// 获取代理：当前组件实例对象——需要这个才能访问到main.js中的$axios变量
let proxy=getCurrentInstance().proxy

let isCode=ref(true)  // 控制邮箱和验证码锁定与否、按钮的显示与否
// let email=ref('2929359930@qq.com')  // 接收邮箱
let email=ref('2929359930@qq.com')  // 接收邮箱
let code=ref('')   // 接收验证码

let router=useRouter()

// 注册页切换（仅 UI）
let isRegister=ref(false)
let isShowRegister=ref(true)
let regUsername=ref('')
let regEmail=ref('')

// 登录/注册方式切换（仅 UI，无业务逻辑）：'email' | 'password'
let authWay=ref('email')
let pwdLoginUsername=ref('')
let pwdLoginPassword=ref('')

let pwdRegUsername=ref('')
let pwdRegEmail=ref('')
let pwdRegPassword=ref('')

/*------------------------------------------------*/

// 切换注册页函数，不管
function showRegisterPage(){
  isRegister.value=true

  // 清空
  regUsername.value=''
  regEmail.value=''
  // email.value=''
  regCode.value=''
}

// 切换登录页函数，不管
function backToLoginPage(){
  isRegister.value=false
}

// 以下仅用于页面切换展示，无业务逻辑，不管
function showPwdLoginPage(){
  authWay.value='password'
  isRegister.value=false
  pwdLoginUsername.value=''
  pwdLoginPassword.value=''
}

// 仅用于页面切换展示，无业务逻辑，不管
function showEmailLoginPage(){
  authWay.value='email'
  isRegister.value=false
}

// 不管
function showPwdRegisterPage(){
  authWay.value='password'
  isRegister.value=true
  pwdRegUsername.value=''
  pwdRegEmail.value=''
  pwdRegPassword.value=''
}

// 不管
function showEmailRegisterPage(){
  authWay.value='email'
  isRegister.value=true
}

/*------------------------------------------------*/

// 发送验证码函数
function sendEmail(){
  // 测试代码
  // ElMessage.info('发送验证码')
  // sessionStorage.setItem('username', 'zz')
  // isCode.value=!isCode.value  // 确认发送成功后，将按钮改为验证码
  // console.log(isCode.value)

  // 获取邮箱，使用了v-model双向绑定，所以直接使用变量即可
  let sender=email.value

  // 接下来请求服务器发送验证码到该邮箱
  proxy.$axios({
    url:'user/sendVerifyCode',  // 服务器对应接口的地址
    method:'get',  // 请求方式
    params:{  // 请求参数，要和后端的形参一致，否则后端无法接收
      email:sender,
    }
  }).then(res=> {  // 获取请求成功返回的数据：code、msg、data
    // res是一个对象，有data属性，data属性中包含了code、msg、data
    if (res.data.code===200){
      let data=res.data.data;
      isCode.value=!isCode.value  // 确认发送成功后，将按钮改为验证

      console.log(isCode.value)

      sessionStorage.setItem('username', data)  // 去后端返回用户名放在data中
      ElMessage.info('成功发送验证码')
    }
    else{
      ElMessage.error('发送失败！请重试！')
    }
  });
}

// 登录函数1：验证验证码
function checkCode(){
  console.log('nihao')

  // 测试代码
  // ElMessage.success("验证成功")
  //
  // // 延迟函数setTimeout(function, time)：延迟time ms，然后执行函数
  // setTimeout(()=>{
  //   router.push('/chat')  // 路由跳转，参数为目标页面路径
  // }, 1000)

  // 控制锁定、显示与否
  isCode.value=!isCode.value
  console.log(isCode.value)
  // 获取邮箱和验证码
  let sender=email.value
  let validCode=code.value

  // 构造实体类，用于封装请求参数传递给后端
  let codeEntity={
    email:sender,
    code:validCode,
  }

  console.log(validCode)

  proxy.$axios({
    url:'user/validateCode',
    method:'post',
    data:JSON.stringify(codeEntity),  // 将实体类转换为json字符串，用于传递给后端
  }).then(res=>{
    if (res.data.code===200){
      let token=res.data.data.access_token;

      ElMessage.success('验证成功，欢迎！(*^▽^*)')

      if (token){
        // 缓存token、user_id、username、role_name
        sessionStorage.setItem('token', token)  // 将token存储到sessionStorage中
        sessionStorage.setItem('user_id', res.data.data.user_id)
        sessionStorage.setItem('username', res.data.data.username)
        sessionStorage.setItem('role_name', res.data.data.role)
      }
      setTimeout(()=>{
         // 方式1：不使用代理
         router.push('/chat')
      }, 1000)

      // 方式2：验证成功后，跳转到TestOne页面
      // proxy.$router.push('/testOne')
    }
    else{
      ElMessage.error('验证码错误！请重试！!!!∑(ﾟДﾟノ)ノ')
    }
  })
}


// 注册函数1：邮箱+验证码
function registerWithEmail(){
  proxy.$axios({
    url:'user/registerWithEmail',
    method:'post',
    data:JSON.stringify({
      username: regUsername.value,
      email: email.value,
    })
  }).then(res=>{
    if (res.data.code===200){
      ElMessage.success("注册成功！请在邮箱中查收验证码！(๑╹◡╹)ﾉ\"\"\"")

      // 使用注册邮箱发码；成功后再切换为【点击验证】，避免发码失败也切按钮
      proxy.$axios({
        url:'user/sendVerifyCode',
        method:'get',
        params:{
          email:email.value,
        }
      }).then(sendRes=>{
        let sendCode=sendRes.data.code
        let sendData=sendRes.data.data
        if (sendCode===200){
          isShowRegister.value=false

          sessionStorage.setItem('username', sendData)

          ElMessage.info('成功发送验证码')
        }
        else{
          ElMessage.error('发送失败！请重试！')
        }
      })

      // 这里不用跳转，会使用验证码验证函数跳转
      // 也不用缓存任何用户信息，验证码验证函数会缓存用户信息
    }
    else{
      ElMessage.error("注册失败！该邮箱可能已被注册！(；´д｀)ゞ")
    }
  });
}


// 注册函数2：用户名+邮箱号+密码注册
function registerWithPwd(){
  proxy.$axios({
    url: 'user/registerWithPwd',
    method: 'post',
    data: JSON.stringify({
      'username':pwdRegUsername.value,
      'email': pwdRegEmail.value,
      'password': pwdRegPassword.value
    })
  }).then(res=>{
    if (res.data.code===200){
      let token=res.data.data.access_token

      if (token){ // 不要写token!=null，因为有token为undefine的情况
        // 保存token、username、user_id、role_name
        sessionStorage.setItem('token', token)
        sessionStorage.setItem('user_id', res.data.data.user_id)
        sessionStorage.setItem('username', res.data.data.username)
        sessionStorage.setItem('role_name', res.data.data.role)
      }
      ElMessage.success("注册成功，即将登录！(๑╹◡╹)ﾉ\"\"\"")
      setTimeout(()=>{  // 跳转
         router.push('/chat')
      }, 1000)
    }
    else{
      ElMessage.error("注册失败！该邮箱可能已被注册！(；´д｀)ゞ")
    }
  });
}


// 登录函数2：用户名+密码登录
function loginWithPwd(){
  proxy.$axios({
    url:'user/loginWithPwd',
    method:'post',
    data: JSON.stringify({
      'username': pwdLoginUsername.value,
      'password': pwdLoginPassword.value
    })
  }).then(res=>{
    if (res.data.code===200){
      ElMessage.success("登录成功！(๑╹◡╹)ﾉ\"\"\"")
      let token=res.data.data.access_token

      // 保存token、username、user_id、role_name
      sessionStorage.setItem('token', token)
      sessionStorage.setItem('user_id', res.data.data.user_id)
      sessionStorage.setItem('username', res.data.data.username)
      sessionStorage.setItem('role_name', res.data.data.role)

      setTimeout(()=>{
        router.push('/chat')
      }, 1000)

    }
    else{
      ElMessage.error("登录失败！用户名或密码错误！(；´д｀)ゞ")
    }
  });
}


/* ---------- 企鹅互动（三态切换 / 眼睛跟随，不改业务逻辑） ---------- */
const penguinRef = ref(null)
const eyeOffset = ref({ x: 0, y: 0 })
const eyeScale = ref(1)
const isTyping = ref(false)
const isPeeking = ref(false)
// happy=欢迎挥手 | peek=偷看 | shy=验证码害羞
const penguinMood = ref('happy')
const EYE_MAX_DISTANCE = 5

const PENGUINS = {
  happy: {
    body: '/penguin-happy.png',
    eye: '/penguin-eye-shared.png',
    aspect: '682 / 1024',
    eyeLeft: '43.26%',
    eyeTop: '16.80%',
    eyeWidth: '5.4%',
    centerX: 0.4326,
    centerY: 0.168,
    maxDist: 5,
  },
  peek: {
    body: '/penguin-character.png',
    eye: '/penguin-eye.png',
    // 与 LoginTest 一致的白眼窝定位
    eyeLeft: '54.4%',
    eyeTop: '9.57%',
    eyeWidth: '3.9%',
    eyeAspect: '65 / 70',
    centerX: 0.544,
    centerY: 0.0955,
    maxDist: 5,
  },
  shy: {
    body: '/penguin-shy.png',
    eye: '/penguin-eye-shy.png',
    aspect: '682 / 1024',
    eyeLeft: '54.4%',
    eyeTop: '22.41%',
    eyeWidth: '5.4%',
    centerX: 0.544,
    centerY: 0.2241,
    maxDist: 4,
  },
}

const activePenguin = computed(() => PENGUINS[penguinMood.value])

let eyeRafId = null
let pendingMouseX = 0
let pendingMouseY = 0
let eyeNeedsUpdate = false
let peekTimeout = null
let blurResetTimeout = null

function clearPeekSchedule() {
  if (peekTimeout) {
    clearTimeout(peekTimeout)
    peekTimeout = null
  }
  isPeeking.value = false
}

function onOtherFieldFocus() {
  if (blurResetTimeout) {
    clearTimeout(blurResetTimeout)
    blurResetTimeout = null
  }
  eyeOffset.value = { x: 0, y: 0 }
  eyeScale.value = 1.08
  penguinMood.value = 'peek'
  isTyping.value = true
  eyeNeedsUpdate = true
  schedulePeek()
}

function onCodeFieldFocus() {
  if (blurResetTimeout) {
    clearTimeout(blurResetTimeout)
    blurResetTimeout = null
  }
  clearPeekSchedule()
  eyeOffset.value = { x: 0, y: 0 }
  eyeScale.value = 1.12
  penguinMood.value = 'shy'
  isTyping.value = false
  eyeNeedsUpdate = true
}

function onFieldBlur() {
  // 延迟复位，避免在字段间切换时动画闪断
  blurResetTimeout = setTimeout(() => {
    eyeOffset.value = { x: 0, y: 0 }
    eyeScale.value = 1
    penguinMood.value = 'happy'
    isTyping.value = false
    clearPeekSchedule()
    eyeNeedsUpdate = true
  }, 140)
}

function schedulePeek() {
  if (peekTimeout) clearTimeout(peekTimeout)
  // 偷看态偶尔“探头”一眼：眼睛略放大并探身
  const delay = 900 + Math.random() * 1600
  peekTimeout = setTimeout(() => {
    if (penguinMood.value !== 'peek' || !isTyping.value) return
    isPeeking.value = true
    eyeScale.value = 1.18
    setTimeout(() => {
      isPeeking.value = false
      eyeScale.value = (penguinMood.value === 'peek' && isTyping.value) ? 1.08 : 1
      if (penguinMood.value === 'peek' && isTyping.value) schedulePeek()
    }, 700)
  }, delay)
}

function updateEyeOffset() {
  if (eyeNeedsUpdate && penguinRef.value) {
    eyeNeedsUpdate = false
    const cfg = activePenguin.value
    const rect = penguinRef.value.getBoundingClientRect()
    const cx = rect.left + rect.width * cfg.centerX
    const cy = rect.top + rect.height * cfg.centerY

    const maxDist = cfg.maxDist || EYE_MAX_DISTANCE

    if (penguinMood.value === 'peek') {
      // 偷看：恢复眼睛跟随鼠标；探头时幅度略大
      const dx = pendingMouseX - cx
      const dy = pendingMouseY - cy
      const limit = isPeeking.value ? maxDist + 2 : maxDist
      const dist = Math.min(Math.sqrt(dx * dx + dy * dy), limit)
      const angle = Math.atan2(dy, dx)
      eyeOffset.value = {
        x: Math.cos(angle) * dist,
        y: Math.sin(angle) * dist,
      }
      if (isTyping.value && !isPeeking.value && eyeScale.value < 1.05) {
        eyeScale.value = 1.08
      }
    } else if (penguinMood.value === 'shy') {
      // 害羞：原生眼，加大跟随幅度让动态更明显
      const dx = pendingMouseX - cx
      const dy = pendingMouseY - cy
      const dist = Math.min(Math.sqrt(dx * dx + dy * dy), maxDist)
      const angle = Math.atan2(dy, dx)
      eyeOffset.value = {
        x: Math.cos(angle) * dist,
        y: Math.sin(angle) * dist,
      }
      if (eyeScale.value < 1.12) eyeScale.value = 1.12
    } else {
      // 欢迎挥手：自由跟随鼠标
      const dx = pendingMouseX - cx
      const dy = pendingMouseY - cy
      const dist = Math.min(Math.sqrt(dx * dx + dy * dy), maxDist)
      const angle = Math.atan2(dy, dx)
      eyeOffset.value = {
        x: Math.cos(angle) * dist,
        y: Math.sin(angle) * dist,
      }
    }
  }
  eyeRafId = requestAnimationFrame(updateEyeOffset)
}

function handleEyeMouseMove(e) {
  pendingMouseX = e.clientX
  pendingMouseY = e.clientY
  eyeNeedsUpdate = true
}

onMounted(() => {
  window.addEventListener('mousemove', handleEyeMouseMove, { passive: true })
  eyeRafId = requestAnimationFrame(updateEyeOffset)
})

onUnmounted(() => {
  window.removeEventListener('mousemove', handleEyeMouseMove)
  if (eyeRafId) cancelAnimationFrame(eyeRafId)
  if (peekTimeout) clearTimeout(peekTimeout)
  if (blurResetTimeout) clearTimeout(blurResetTimeout)
})

</script>


<!--*********************************************-->


<style scoped>
.login-page {
  display: grid;
  grid-template-columns: 1fr 1fr;
  min-height: 100vh;
  max-height: 100vh;
  width: 100%;
  margin: 0;
  padding: 0;
  overflow: hidden;
  background: #fff;
}

.left-section {
  position: relative;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  /* 白底 + 灰网格，弱化企鹅白边 */
  background: #ffffff;
  padding: 3rem;
  color: #374151;
}

.logo-section {
  position: relative;
  z-index: 20;
}

.logo-link {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 1.125rem;
  font-weight: 600;
  color: inherit;
}

.logo-image {
  width: 32px;
  height: 32px;
  object-fit: contain;
  background: rgba(107, 114, 128, 0.1);
  backdrop-filter: blur(4px);
  padding: 0.25rem;
  border-radius: 0.5rem;
}

.characters-section {
  position: relative;
  z-index: 20;
  display: flex;
  align-items: flex-end;
  justify-content: center;
  flex: 1;
  min-height: 0;
  padding: 1rem 0;
}

.penguin-stage {
  /* 固定正方形舞台，切换时尺寸不变，避免 out-in 空隙导致眼位闪错 */
  position: relative;
  width: min(460px, 92%);
  aspect-ratio: 1;
  height: auto;
  display: flex;
  align-items: flex-end;
  justify-content: center;
  user-select: none;
  background: transparent;
  transform-origin: 50% 92%;
  transition: transform 0.65s cubic-bezier(0.4, 0, 0.2, 1);
}

.penguin-stage.is-typing {
  /* 偷看态：探头伸向表单 */
  transform: skewX(-6deg) translateX(18px) scaleY(1.08) scaleX(0.98);
}

.penguin-stage.is-peeking {
  transform: skewX(-10deg) translateX(34px) translateY(-10px) scaleY(1.14) scaleX(0.96);
}

.penguin-frame {
  position: relative;
  display: flex;
  align-items: flex-end;
  justify-content: center;
  width: 100%;
  height: 100%;
  background: transparent;
}

.penguin-inner {
  position: relative;
  height: 100%;
  width: auto;
  max-width: 100%;
  line-height: 0;
  transform-origin: 50% 90%;
}

.penguin-body {
  display: block;
  height: 100%;
  width: auto;
  max-width: 100%;
  object-fit: contain;
  background: transparent;
  pointer-events: none;
  transition: filter 0.5s ease;
}

.penguin-stage.is-typing .penguin-body {
  filter: drop-shadow(8px 12px 18px rgba(0, 0, 0, 0.22));
}

/* 眼窝位置由各企鹅配置动态设置（偷看参数对齐 LoginTest） */
.eye-socket {
  position: absolute;
  transform: translate(-50%, -50%);
  display: flex;
  align-items: center;
  justify-content: center;
  will-change: transform;
  pointer-events: none;
  z-index: 2;
  transform-origin: center center;
  /* 不过渡 left/top，避免切换时眼睛从旧坐标滑过去像错位 */
  transition: none;
}

.penguin-eye {
  width: 100%;
  height: 100%;
  object-fit: contain;
  display: block;
  filter: drop-shadow(0 1px 1px rgba(0, 0, 0, 0.25));
}

/* 切换企鹅：淡入淡出 + 轻微上弹（缩放交给整层，身体眼睛同步） */
.penguin-swap-enter-active {
  animation: penguin-pop-in 0.4s cubic-bezier(0.34, 1.45, 0.64, 1);
}

.penguin-swap-leave-active {
  transition: opacity 0.16s ease, transform 0.16s ease;
}

.penguin-swap-leave-to {
  opacity: 0;
  transform: translateY(10px);
}

@keyframes penguin-pop-in {
  0% {
    opacity: 0;
    transform: translateY(18px) scale(0.92);
  }
  100% {
    opacity: 1;
    transform: translateY(0) scale(1);
  }
}


.footer-links {
  position: relative;
  z-index: 20;
  display: flex;
  align-items: center;
  gap: 2rem;
  font-size: 0.875rem;
  color: rgba(55, 65, 81, 0.7);
}

.footer-link {
  color: inherit;
}

.grid-overlay {
  position: absolute;
  inset: 0;
  background-image:
    linear-gradient(rgba(107, 114, 128, 0.18) 1px, transparent 1px),
    linear-gradient(90deg, rgba(107, 114, 128, 0.18) 1px, transparent 1px);
  background-size: 20px 20px;
  pointer-events: none;
}

.blur-circle {
  position: absolute;
  border-radius: 50%;
  filter: blur(96px);
  pointer-events: none;
}

.blur-circle-1 {
  top: 25%;
  right: 25%;
  width: 16rem;
  height: 16rem;
  background: rgba(156, 163, 175, 0.18);
}

.blur-circle-2 {
  bottom: 25%;
  left: 25%;
  width: 24rem;
  height: 24rem;
  background: rgba(209, 213, 219, 0.22);
}

.right-section {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 2rem;
  background: linear-gradient(to bottom right, #9ca3af, #6b7280, #4b5563);
  overflow-y: auto;
}

.login-card {
  position: relative;
  z-index: 1;
  width: 100%;
  max-width: 420px;
  padding: 8px 4px;
  background: transparent;
  border: none;
  box-shadow: none;
}

.mobile-logo {
  display: none;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
  font-size: 1.125rem;
  font-weight: 600;
  margin-bottom: 2.5rem;
  color: #f9fafb;
}

.login-header {
  margin-bottom: 2.5rem;
  text-align: center;
}

.login-title {
  margin: 0 0 0.5rem;
  font-size: 1.875rem;
  font-weight: 700;
  letter-spacing: -0.025em;
  color: #ffffff;
  font-family: "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif;
}

.login-subtitle {
  margin: 0;
  font-size: 0.875rem;
  color: rgba(243, 244, 246, 0.78);
  line-height: 1.5;
}

.login-form {
  display: flex;
  flex-direction: column;
  gap: 1.25rem;
}

.field {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.field-label {
  font-size: 0.875rem;
  font-weight: 500;
  color: rgba(243, 244, 246, 0.92);
}

.actions {
  margin-top: 0.25rem;
}

.action-btn {
  width: 100%;
  font-weight: 600;
  letter-spacing: 0.04em;
}

.register-row {
  margin-top: 2rem;
  text-align: center;
  font-size: 0.875rem;
}

.register-hint {
  color: rgba(243, 244, 246, 0.72);
}

.register-btn {
  margin-left: 6px;
  border: none;
  background: transparent;
  color: #ffffff;
  font-size: 0.875rem;
  font-weight: 600;
  cursor: pointer;
  padding: 0;
  font-family: inherit;
}

.register-btn:hover {
  text-decoration: underline;
}

.login-card :deep(.el-input__wrapper) {
  border-radius: 0.5rem;
  box-shadow: 0 0 0 1.5px rgba(255, 255, 255, 0.35) inset;
  background: rgba(255, 255, 255, 0.95);
}

.login-card :deep(.el-input__wrapper:hover) {
  box-shadow: 0 0 0 1.5px rgba(255, 255, 255, 0.55) inset;
}

.login-card :deep(.el-input__wrapper.is-focus) {
  box-shadow: 0 0 0 1.5px #e5e7eb inset !important;
}

.login-card :deep(.el-button--primary) {
  --el-button-bg-color: #111827;
  --el-button-border-color: #111827;
  --el-button-hover-bg-color: #1f2937;
  --el-button-hover-border-color: #1f2937;
  --el-button-active-bg-color: #030712;
  --el-button-active-border-color: #030712;
  border-radius: 0.5rem;
  height: 3rem;
}

.login-card :deep(.el-button--success) {
  border-radius: 0.5rem;
  height: 3rem;
}

@media (max-width: 1024px) {
  .login-page {
    grid-template-columns: 1fr;
  }

  .left-section {
    display: none;
  }

  .mobile-logo {
    display: flex;
  }

  .right-section {
    padding: 1.5rem;
  }
}

@media (max-width: 480px) {
  .login-title {
    font-size: 1.5rem;
  }
}
</style>
