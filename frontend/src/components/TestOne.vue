<template>
  <div>
    <form>
<!--
    v-model 双向绑定
    使v-model=变量名的变量=js中的变量=函数传参的变量
    任意一处变化都将同步到其他地方
-->
      邮箱号：<input type="text" :disabled="!isCode" v-model="email">
      <br>
      验证码：<input type="text" :disabled="isCode" v-model="code">
      <br>
      <button type="button" @click="sendEmail" v-show="isCode">发送验证码</button>
      <button type="button" @click="checkCode" v-show="!isCode">验证验证码</button>
    </form>

    <br>
    <hr>

  <!-- 循环 -->
    <div>
      <table>
        <h1>循环1：使用table</h1>
        <tr v-for="(item, index) in messages">
          <!-- v-for用法和python中的for差不多，这里多了= -->
          <!-- 在页面中取出js中定义的变量，使用插值表达式访问：{{变量名}}} -->
          {{item.content}}
        </tr>
      </table>
    </div>
<!--
  v-for中，使用方式和python的for差不多
  语法格式为：多一个=
    <标签 v-for="(迭代得到内容，索引) in 变量对象"></标签>
-->
    <hr>
    <br>

    <div>
      <h1>循环2：使用div</h1>
      <!-- 通常情况下：使用div+v-for展示更常用 -->
      <div v-for="(item, index) in messages">
        {{item.content}}
      </div>
    </div>

  </div>

  <br>
  <hr>

  <div>
    <h1>与AI对话</h1>
    输入你的问题：<input type="text" v-model="question"> <br>
    <button type="button" @click="chatWithAI">提问</button>
  </div>
</template>

<!--*********************************************-->

<script setup>
// 导入响应式数据 ref 函数 --- 用于定义变量
import {ref, getCurrentInstance} from 'vue'

// 定义变量：使用let关键字，定义的结果是一个对象，有value属性，访问：变量名.value
let isDisabled=ref(false);
let isCode=ref(true)  // 控制验证码输入框是否可以输入

// 邮箱和验证码
let email=ref('')
let code=ref('')

// 用户问题
let question=ref('')

// 用于模拟显示对话数据——一个数组，数组里面的元素是js对象，在python中就是字典，但有区别
let messages = ref([
    {role: 'assistant', content: '你好，我是AI，你可以向我提问任何问题。'},
    {role: 'user', content: '你叫什么名字？'},
    {role: 'assistant', content: '我叫ChatGPT，一个基于OpenAI的AI模型。'},
    {role: 'user', content: '你喜欢什么书？'},
    {role: 'assistant', content: '我非常喜欢《哈利波特》系列，以及《1984》和《安徒生童话》。'},
    {role: 'user', content: '你喜欢什么电影？'},
    {role: 'assistant', content: '我非常喜欢《唐顿庄园》'}
])


/*------------------------------------------------*/

// 定义函数
// 语法：function 函数名称(形参){函数体}
function sendEmail(){
  isCode.value=!isCode.value  // 访问变量
  consle.log(email.value)  // js中的输出语句，打印到浏览器控制台，不在IDE
}

function checkCode(){
  console.log(email.value, code.value);
}


function chatWithAI(){
  let ques=question.value
  console.log(ques)

  proxy.$axios({
    url:'test/ragChatStreamSSE',
    method:'post',
    params:{
      question:JSON.stringify(ques),
    }
  }).fetch(res=>{

  })
}



</script>



<!--*********************************************-->


<style scoped>

</style>