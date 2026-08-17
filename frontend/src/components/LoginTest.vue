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
          ref="penguinRef"
          class="penguin-stage"
          :class="{ 'is-typing': isTyping, 'is-peeking': isPeeking }"
        >
          <img
            class="penguin-body"
            src="/penguin-character.png"
            alt="penguin"
            draggable="false"
          />
          <!-- 单只可动眼睛：叠在白眼窝上，整体缩小适配抠图尺寸 -->
          <div
            class="eye-socket"
            :style="{
              transform: `translate(calc(-50% + ${eyeOffset.x}px), calc(-50% + ${eyeOffset.y}px)) scale(${eyeScale})`,
            }"
          >
            <img
              class="penguin-eye"
              src="/penguin-eye.png"
              alt=""
              draggable="false"
            />
          </div>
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
                @focus="onFieldFocus"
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
                @focus="onFieldFocus"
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
                @focus="onFieldFocus"
                @blur="onFieldBlur"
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
                @focus="onFieldFocus"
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
                @focus="onFieldFocus"
                @blur="onFieldBlur"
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
  </div>
</template>

<!--*********************************************-->

<script setup>
// 导入响应式数据 ref 函数 --- 用于定义变量
import {ref, getCurrentInstance, onMounted, onUnmounted} from "vue";
import {useRouter} from 'vue-router'
import {ElMessage} from 'element-plus'
import {Message, Key, User} from "@element-plus/icons-vue";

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

/* ---------- 企鹅互动（眼睛跟随 / 输入偷看，不改业务逻辑） ---------- */
const penguinRef = ref(null)
const eyeOffset = ref({ x: 0, y: 0 })
const eyeScale = ref(1)
const isTyping = ref(false)
const isPeeking = ref(false)
const EYE_MAX_DISTANCE = 5
// 与 .eye-socket 的 left/top 百分比一致（原图白眼窝中心）
const EYE_CENTER_X = 0.544
const EYE_CENTER_Y = 0.0955

let eyeRafId = null
let pendingMouseX = 0
let pendingMouseY = 0
let eyeNeedsUpdate = false
let peekTimeout = null
let blurResetTimeout = null

function onFieldFocus() {
  if (blurResetTimeout) {
    clearTimeout(blurResetTimeout)
    blurResetTimeout = null
  }
  isTyping.value = true
  eyeScale.value = 1.22
  eyeOffset.value = { x: 4, y: 3 }
  eyeNeedsUpdate = true
  schedulePeek()
}

function onFieldBlur() {
  // 延迟复位，避免在字段间切换时动画闪断
  blurResetTimeout = setTimeout(() => {
    isTyping.value = false
    isPeeking.value = false
    eyeScale.value = 1
    eyeNeedsUpdate = true
    if (peekTimeout) {
      clearTimeout(peekTimeout)
      peekTimeout = null
    }
  }, 120)
}

function schedulePeek() {
  if (peekTimeout) clearTimeout(peekTimeout)
  // 输入时偶尔“偷看”一眼：眼睛放大并探头
  const delay = 900 + Math.random() * 1600
  peekTimeout = setTimeout(() => {
    if (!isTyping.value) return
    isPeeking.value = true
    eyeScale.value = 1.55
    setTimeout(() => {
      isPeeking.value = false
      eyeScale.value = isTyping.value ? 1.22 : 1
      if (isTyping.value) schedulePeek()
    }, 700)
  }, delay)
}

function updateEyeOffset() {
  if (eyeNeedsUpdate && penguinRef.value) {
    eyeNeedsUpdate = false
    const rect = penguinRef.value.getBoundingClientRect()
    const cx = rect.left + rect.width * EYE_CENTER_X
    const cy = rect.top + rect.height * EYE_CENTER_Y

    // 输入中：目光偏向表单；偷看时更夸张看向右下
    if (isTyping.value) {
      const targetX = isPeeking.value ? 6 : 4
      const targetY = isPeeking.value ? 5 : 3
      eyeOffset.value = { x: targetX, y: targetY }
      if (!isPeeking.value && eyeScale.value < 1.15) {
        eyeScale.value = 1.22
      }
    } else {
      const dx = pendingMouseX - cx
      const dy = pendingMouseY - cy
      const dist = Math.min(Math.sqrt(dx * dx + dy * dy), EYE_MAX_DISTANCE)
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
  overflow: hidden;
  background: #fff;
}

.left-section {
  position: relative;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  background: linear-gradient(to bottom right, #9ca3af, #6b7280, #4b5563);
  padding: 3rem;
  color: white;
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
  background: rgba(255, 255, 255, 0.12);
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
  position: relative;
  width: min(460px, 92%);
  aspect-ratio: 1;
  user-select: none;
  background: transparent;
  transform-origin: 50% 88%;
  transition: transform 0.65s cubic-bezier(0.4, 0, 0.2, 1);
}

.penguin-stage.is-typing {
  /* 输入时探头伸向表单：略拉长 + 右倾 */
  transform: skewX(-6deg) translateX(18px) scaleY(1.08) scaleX(0.98);
}

.penguin-stage.is-peeking {
  transform: skewX(-10deg) translateX(34px) translateY(-10px) scaleY(1.14) scaleX(0.96);
}

.penguin-body {
  display: block;
  width: 100%;
  height: 100%;
  object-fit: contain;
  background: transparent;
  pointer-events: none;
  transition: filter 0.5s ease;
}

.penguin-stage.is-typing .penguin-body {
  filter: drop-shadow(8px 12px 18px rgba(0, 0, 0, 0.22));
}

/* 白眼窝约在 54.4% / 9.57%；抠图眼睛偏大，在此缩小适配 */
.eye-socket {
  position: absolute;
  left: 54.4%;
  top: 9.57%;
  width: 3.9%;
  aspect-ratio: 65 / 70;
  transform: translate(-50%, -50%);
  display: flex;
  align-items: center;
  justify-content: center;
  will-change: transform;
  transition: transform 0.18s cubic-bezier(0.34, 1.2, 0.64, 1);
  pointer-events: none;
  z-index: 2;
  transform-origin: center center;
}

.penguin-eye {
  width: 100%;
  height: 100%;
  object-fit: contain;
  display: block;
  filter: drop-shadow(0 1px 1px rgba(0, 0, 0, 0.25));
}


.footer-links {
  position: relative;
  z-index: 20;
  display: flex;
  align-items: center;
  gap: 2rem;
  font-size: 0.875rem;
  color: rgba(31, 41, 55, 0.75);
}

.footer-link {
  color: inherit;
}

.grid-overlay {
  position: absolute;
  inset: 0;
  background-image:
    linear-gradient(rgba(255, 255, 255, 0.05) 1px, transparent 1px),
    linear-gradient(90deg, rgba(255, 255, 255, 0.05) 1px, transparent 1px);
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
  background: rgba(156, 163, 175, 0.2);
}

.blur-circle-2 {
  bottom: 25%;
  left: 25%;
  width: 24rem;
  height: 24rem;
  background: rgba(209, 213, 219, 0.2);
}

.right-section {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 2rem;
  background: #ffffff;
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
  color: #111827;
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
  color: #111827;
  font-family: "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif;
}

.login-subtitle {
  margin: 0;
  font-size: 0.875rem;
  color: #6b7280;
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
  color: #374151;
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
  color: #6b7280;
}

.register-btn {
  margin-left: 6px;
  border: none;
  background: transparent;
  color: #111827;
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
  box-shadow: 0 0 0 1.5px rgba(229, 231, 235, 0.9) inset;
  background: #fff;
}

.login-card :deep(.el-input__wrapper:hover) {
  box-shadow: 0 0 0 1.5px #d1d5db inset;
}

.login-card :deep(.el-input__wrapper.is-focus) {
  box-shadow: 0 0 0 1.5px #6366f1 inset !important;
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
