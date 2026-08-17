<template>
  <div class="chat-page" :class="{ 'is-sidebar-collapsed': sidebarCollapsed }">
    <!-- 收起后：左上角快捷栏（仅样式） -->
    <div class="collapsed-dock">
      <img class="collapsed-logo" src="/logo.png" alt="logo" />
      <div class="collapsed-pill">
        <button type="button" class="dock-btn" title="展开侧边栏" @click="sidebarCollapsed = false">
          <svg class="dock-svg" viewBox="0 0 24 24" fill="none" aria-hidden="true">
            <rect x="3" y="4" width="18" height="16" rx="2" stroke="currentColor" stroke-width="1.6"/>
            <path d="M9 4v16" stroke="currentColor" stroke-width="1.6"/>
          </svg>
        </button>
        <button type="button" class="dock-btn" title="搜索" @click="popUpSearch">
          <el-icon :size="18"><Search /></el-icon>
        </button>
        <button type="button" class="dock-btn" title="开启新对话" @click="newChat">
          <el-icon :size="18"><ChatLineSquare /></el-icon>
        </button>
      </div>
    </div>

    <!-- 左侧：历史记录 + 底部个人 -->
    <aside class="sidebar">
      <div class="sidebar-inner">
      <div class="sidebar-top">
        <div class="brand-row">
          <div class="brand">
            <img class="brand-mark" src="/logo.png" alt="logo" />
            <span class="brand-name">GuinPen chaT</span>
          </div>
          <div class="brand-actions">
            <button type="button" class="icon-btn" title="搜索" @click="popUpSearch">
              <el-icon :size="18"><Search /></el-icon>
            </button>
            <button type="button" class="icon-btn" title="收起侧边栏" @click="sidebarCollapsed = true">
              <svg class="dock-svg" viewBox="0 0 24 24" fill="none" aria-hidden="true">
                <rect x="3" y="4" width="18" height="16" rx="2" stroke="currentColor" stroke-width="1.6"/>
                <path d="M9 4v16" stroke="currentColor" stroke-width="1.6"/>
              </svg>
            </button>
          </div>
        </div>
        <el-button class="new-chat-btn" round plain @click="newChat">开启新对话</el-button>
      </div>

      <el-scrollbar class="history-scroll">

        <div class="history-list">
          <!-- 置顶分组：置顶时间越晚越靠上 -->
          <div v-if="pinnedHistoryList.length" class="history-group">
            <div class="history-date">置顶</div>
            <div
              v-for="(item, index) in pinnedHistoryList"
              :key="'pin-' + (item.historyId ?? index)"
              class="history-item"
              :class="{ active: item.active, 'is-renaming': renamingHistoryId === item.historyId }"
              @click="renamingHistoryId === item.historyId ? undefined : query_detail_conversation(username, item.historyId)"
            >
              <el-icon :size="16" class="history-icon">
                <ChatLineSquare />
              </el-icon>
              <div class="history-content">
                <input
                  v-if="renamingHistoryId === item.historyId"
                  ref="renameInputRef"
                  v-model="newTopic"
                  class="history-title-input"
                  type="text"
                  @click.stop
                  @keydown.enter.prevent="confirm_rename"
                  @keydown.esc.prevent="cancel_rename"
                  @blur="confirm_rename"
                />
                <template v-else>
                  <span class="history-title">{{ item.title }}</span>
                  <span class="history-time">{{ item.time }}</span>
                </template>
              </div>
              <el-popover
                v-if="renamingHistoryId !== item.historyId"
                placement="right-start"
                :width="148"
                trigger="click"
                :show-arrow="false"
                popper-class="history-more-popper"
              >
                <template #reference>
                  <el-icon :size="14" class="history-more" @click.stop>
                    <MoreFilled />
                  </el-icon>
                </template>
                <div class="history-menu">
                  <button type="button" class="history-menu-item" @click.stop="start_rename(item)">
                    <el-icon :size="15"><EditPen /></el-icon>
                    <span>重命名</span>
                  </button>

                  <button
                    type="button"
                    class="history-menu-item"
                    @click.stop="mount_cancel_top_conversation_record(item.historyId)"
                  >
                    <el-icon :size="15"><Top /></el-icon>
                    <span>取消置顶</span>
                  </button>

                  <button type="button" class="history-menu-item">
                    <el-icon :size="15"><Share /></el-icon>
                    <span>分享</span>
                  </button>
                  <button type="button" class="history-menu-item is-danger" @click.stop="confirm_delete_conversation_record(item.historyId)">
                    <el-icon :size="15"><Delete /></el-icon>
                    <span>删除</span>
                  </button>
                </div>
              </el-popover>
            </div>
          </div>

          <!-- 普通历史 -->
          <div v-if="normalHistoryList.length" class="history-group">
            <div
              v-for="(item, index) in normalHistoryList"
              :key="'normal-' + (item.historyId ?? index)"
              class="history-item"
              :class="{ active: item.active, 'is-renaming': renamingHistoryId === item.historyId }"
              @click="renamingHistoryId === item.historyId ? undefined : query_detail_conversation(username, item.historyId)"
            >
              <el-icon :size="16" class="history-icon">
                <ChatLineSquare />
              </el-icon>
              <div class="history-content">
                <input
                  v-if="renamingHistoryId === item.historyId"
                  ref="renameInputRef"
                  v-model="newTopic"
                  class="history-title-input"
                  type="text"
                  @click.stop
                  @keydown.enter.prevent="confirm_rename"
                  @keydown.esc.prevent="cancel_rename"
                  @blur="confirm_rename"
                />
                <template v-else>
                  <span class="history-title">{{ item.title }}</span>
                  <span class="history-time">{{ item.time }}</span>
                </template>
              </div>
              <el-popover
                v-if="renamingHistoryId !== item.historyId"
                placement="right-start"
                :width="148"
                trigger="click"
                :show-arrow="false"
                popper-class="history-more-popper"
              >
                <template #reference>
                  <el-icon :size="14" class="history-more" @click.stop>
                    <MoreFilled />
                  </el-icon>
                </template>
                <div class="history-menu">
                  <button type="button" class="history-menu-item" @click.stop="start_rename(item)">
                    <el-icon :size="15"><EditPen /></el-icon>
                    <span>重命名</span>
                  </button>

                  <button
                    type="button"
                    class="history-menu-item"
                    @click.stop="mount_top_conversation_record(item.historyId)"
                  >
                    <el-icon :size="15"><Top /></el-icon>
                    <span>置顶</span>
                  </button>

                  <button type="button" class="history-menu-item">
                    <el-icon :size="15"><Share /></el-icon>
                    <span>分享</span>
                  </button>
                  <button type="button" class="history-menu-item is-danger" @click.stop="confirm_delete_conversation_record(item.historyId)">
                    <el-icon :size="15"><Delete /></el-icon>
                    <span>删除</span>
                  </button>
                </div>
              </el-popover>
            </div>
          </div>
        </div>

      </el-scrollbar>

      <div class="sidebar-footer">
        <el-avatar :size="36" class="user-avatar">
          {{ (username || 'U').slice(0, 1).toUpperCase() }}
        </el-avatar>
        <div class="user-meta">
          <div class="user-name">{{ username || '未登录用户' }}</div>
          <div class="user-desc">Welcome</div>
        </div>
        <el-popover
          placement="top-end"
          :width="148"
          trigger="click"
          :show-arrow="false"
          popper-class="user-more-popper"
        >
          <template #reference>
            <el-button text class="more-btn">···</el-button>
          </template>
          <div class="user-menu">
            <button type="button" class="user-menu-item is-danger" @click="confirm_logout">
              <el-icon :size="15"><SwitchButton /></el-icon>
              <span>退出登录</span>
            </button>
          </div>
        </el-popover>
      </div>
      </div>
    </aside>

    <!-- 右侧：对话展示 + 输入区 -->
    <main class="main-panel" :class="{ 'is-empty': messages.length === 0 }">
      <!-- 初始态：居中欢迎 + 输入框 -->
      <div v-if="messages.length === 0" class="welcome-center">
        <div class="welcome-hero">
          <img class="welcome-logo" src="/logo.png" alt="logo" />
          <h2 class="welcome-title">欢迎 {{username || '未登录用户'}}！今天心情怎么样？</h2>
          <p class="welcome-desc">基于心理知识库的陪伴式问答，你可以聊聊情绪、压力或人际关系</p>
        </div>

        <div class="suggest-list">
          <button type="button" class="suggest-chip" @click="question = '最近总是焦虑睡不好，有什么缓解方法吗？'">
            最近总是焦虑睡不好，有什么缓解方法吗？
          </button>
          <button type="button" class="suggest-chip" @click="question = '和家人发生冲突后情绪很低落，我该怎么调节？'">
            和家人发生冲突后情绪很低落，我该怎么调节？
          </button>
          <button type="button" class="suggest-chip" @click="question = '工作压力很大时，如何避免情绪崩溃？'">
            工作压力很大时，如何避免情绪崩溃？
          </button>
          <button type="button" class="suggest-chip" @click="question = '如何区分正常情绪波动和需要关注的心理问题？'">
            如何区分正常情绪波动和需要关注的心理问题？
          </button>
        </div>

        <div class="composer welcome-composer">
          <el-input
            v-model="question"
            type="textarea"
            :rows="3"
            resize="none"
            placeholder="和 GuinPen 聊聊你的心情…"
            class="composer-input"
          />
          <div class="composer-footer">
            <span class="composer-hint">可点选上方推荐，或直接写下此刻的感受后发送</span>
            <el-button
              type="primary"
              round
              @click="chat"
              :disabled="isLoading"
            >发送</el-button>
          </div>
        </div>

        <p class="welcome-footnote">内容由 AI 生成，仅供参考，不能替代专业心理咨询或医疗建议</p>
      </div>

      <!-- 对话态：消息列表 + 底部输入 -->
      <template v-else>
        <div class="messages-wrap">
          <el-scrollbar class="messages-scroll">
            <div class="messages-inner">
              <div
                v-for="(item, index) in messages"
                :key="index"
                class="message-row"
                :class="item.role === 'user' ? 'is-user' : 'is-assistant'"
              >
                <div class="message-avatar">
                  <img
                    v-if="item.role !== 'user'"
                    class="ai-avatar-img"
                    src="/ai-avatar.png"
                    alt="AI"
                  />
                  <template v-else>我</template>
                </div>
                <div class="message-bubble">
                  {{ item.content }}
                </div>
              </div>
            </div>
          </el-scrollbar>
        </div>

        <div class="composer-wrap">
          <div class="composer">
            <el-input
              v-model="question"
              type="textarea"
              :rows="3"
              resize="none"
              placeholder="写下你的感受或困惑…"
              class="composer-input"
            />
            <div class="composer-footer">
              <span class="composer-hint">慢慢说就好，输入后点击发送</span>
              <el-button
                type="primary"
                round
                @click="chat"
                :disabled="isLoading"
              >发送</el-button>
            </div>
          </div>
        </div>
      </template>
    </main>

    <!-- 搜索弹层（仅 UI，搜索逻辑自行实现） -->
    <Transition name="search-fade">
      <div
        v-if="showSearch"
        class="search-overlay"
        @click.self="showSearch = false"
      >
        <div class="search-panel" @click.stop>
          <div class="search-bar">
            <el-icon :size="18" class="search-bar-icon"><Search /></el-icon>
            <input
              ref="searchInputRef"
              v-model="searchKeyword"
              class="search-input"
              type="text"
              placeholder="搜索对话内容d(´ω｀*)..."
              @keydown.esc="showSearch = false"
            />
            <button
              type="button"
              class="search-close"
              title="关闭"
              @click="showSearch = false"
            >
              <el-icon :size="16"><Close /></el-icon>
            </button>
          </div>
          <div class="search-result-box">
            <!-- 无关键词时的占位提示 -->
            <div v-if="!searchKeyword.trim()" class="search-result-placeholder">
              搜索之前的问题吧~(・ω<)
            </div>
            <!-- 有关键词但结果为空 -->
            <div
              v-else-if="searchResultList.length === 0"
              class="search-result-placeholder"
            >
              暂无匹配结果，请尝试换个关键词~(✪ω✪)
            </div>
            <!-- 渲染搜索结果列表 -->
            <div v-else class="search-result-list">
              <div
                v-for="(item, index) in searchResultList"
                :key="index"
                class="search-result-item"
                @click="query_detail_conversation(username, item.historyId)"
              >
                <div class="search-result-icon">
                  <el-icon :size="18"><ChatLineSquare /></el-icon>
                </div>
                <div class="search-result-body">
                  <div class="search-result-top">
                    <span class="search-result-q">{{ item.question }}</span>
                    <span class="search-result-time">{{ item.time || '' }}</span>
                  </div>
                  <div class="search-result-a">{{ item.answer }}</div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </Transition>
  </div>
</template>

<!--*********************************************-->

<script setup>
import {useRouter} from 'vue-router'
import {ElMessage, ElMessageBox} from "element-plus"
import {ref, getCurrentInstance, onMounted, nextTick, computed, watch} from "vue";
import {ChatLineSquare, MoreFilled, Search, Close, EditPen, Top, Share, Delete, SwitchButton} from "@element-plus/icons-vue"
import {fetchEventSource} from '@microsoft/fetch-event-source'

let router=useRouter()

let proxy=getCurrentInstance().proxy  // 代理对象

let username=ref('')
let question=ref('')
// let question=ref('hello')  // test

// 对话消息数组
let messages=ref([])

let isLoading=ref(false) // 控制发送按钮锁定与否

// 历史记录占位数据
let historyList=ref([])

// 为了使变量能在不同的函数中共享，需要定义为全局变量，使用SessionStorage也可以
// 存储当前对话窗口的id【本质是hisrtoryId】
// currentChatId记录的就是父节点的historyId
const currentChatId=ref(0)

// 搜索关键词变量
let searchKeyword=ref('')

// 重命名对话标题
let newTopic=ref('')
// 正在行内重命名的历史记录 id（DeepSeek 风格：原标题处直接改）
let renamingHistoryId=ref(null)
let renameInputRef=ref(null)

// 搜索返回的列表
let searchResultList=ref([])


// 前端写死的测试历史（独立变量，与接口返回的 historyList 一并展示），不管
const testHistoryList = [
  {
    historyId: 999,
    title: '测试历史记录',
    time: '2026-08-05 15:00:00',
    active: false,
  },
]

const displayHistoryList = computed(() => [
  ...testHistoryList,
  ...(historyList.value || []),
])

// 置顶列表：置顶时间越晚越靠上，不管
const pinnedHistoryList = computed(() => {
  return displayHistoryList.value
    .filter((item) => isPinnedItem(item))
    .slice()
    .sort((a, b) => getPinnedTimeValue(b) - getPinnedTimeValue(a))
})

// 普通历史列表，不管
const normalHistoryList = computed(() => {
  return displayHistoryList.value.filter((item) => !isPinnedItem(item))
})

// 侧边栏收起状态（仅样式切换）
let sidebarCollapsed=ref(false)

// 搜索弹层显示状态 / 输入关键词（UI）
let showSearch=ref(false)
let searchInputRef=ref(null)  // 用于聚焦搜索框


/*------------------------------------------------*/

// AI对话函数
function chat(){
  isLoading.value=true  // 触发发送按钮锁定
  let myQues=question.value.trim()  // 清除问题左右空格
  question.value=''  // 清空问题

  // 检查用户问题是否为空
  if (myQues.length===0){
    ElMessage.warning("请输入问题！")
    return
  }

  messages.value.push({role:'user', content:myQues})
  messages.value.push({role:'assistant', content:'努力思考中(<ゝω・)☆···'})

  // ----------------------- 构造SSE请求 ----------------------- //
  // 创建参数对象
  let urlSearchParams=new URLSearchParams({
    question: myQues,  // 此处的question必须和后端接口字段一致

    username: username.value,

    // 新增：用于查询之前的对话记录，形成历史上下文，或者为0则新建对话，后端自动更新historyId
    historyId: currentChatId.value,

    // 方式1：token放在请求参数中，这样不安全，但也能实现
    // token: sessionStorage.getItem('token')
  })

  // 方式2：使用第三方封装实现鉴权：本质是fetch、event-source
  const ctrl=new AbortController()

  // 变量，用于一点点拼接流式返回的结果
  let s=''

  // 能定义请求头的EventSource：有bug会重复发请求，推荐使用fetch
  fetchEventSource(
     // 请求路径+请求参数
     'http://localhost:8000/chat/chat?'+ urlSearchParams.toString(),
     {
       method: 'get',
       headers: {
         Authorization: `Bearer ${sessionStorage.getItem('token')}`,
         Accept: 'text/event-stream'
       },
       signal: ctrl.signal,

       // 建立连接
       onopen: (res)=>{
         if (res.ok){
           console.log('SSE连接成功')
           return
         }

         // 有误
         throw new Error(`SSE连接失败${res.status}`)
       },


       // 收流式消息：每收到一条流式消息，就拼接到s中
       onmessage: (e)=>{
         const data=JSON.parse(e.data).content

         // 收到结束符
         if (data==='[--DONE--]'){
           save_conversation_result(myQues, s)  // 保存当前对话记录
           ctrl.abort()  // 中断本次fetch，关闭连接
           isLoading.value=false  // 更改【发送】按钮状态
           return
         }

         // 流式拼接+消息拼接
         s+=data
         // 更新最后一条消息内容：思考中-->回复内容
         messages.value[messages.value.length-1].content=s
       },

       // 监听错误，中断连接
       onerror:(err)=>{
         console.log('SSE连接失败',err)
         ctrl.abort()  // 中断本次fetch，关闭连接
         isLoading.value=false  // 更改【发送】按钮状态
         throw err  //抛出后库不会无限重连，不抛出则会自动重试
       },
     }
 )

}


// 查询左侧历史记录列表函数
function query_history_menu(){
  proxy.$axios({
      url:'/history/queryHistoryMenu',
      method:'get',
      headers: {
        Authorization: `Bearer ${sessionStorage.getItem('token')}`
      },
      params:{
        username:username.value,  // 数据库规定了username唯一才可以使用用户名查找，否则会查出同名用户记录
      }
  }).then(res=>{
      historyList.value=res.data.data
  });
}


// 查询对话记录详情函数
function query_detail_conversation(username ,historyId){
  currentChatId.value=historyId  // 保存当前对话窗口的id【用户点击查询的对话窗口Id】
                                 // 接着聊时，会根据这个id查询对话记录
  proxy.$axios({
      url:'/history/queryHistoryDetail',
      method:'get',
      headers: {
        Authorization: `Bearer ${sessionStorage.getItem('token')}`
      },
      params:{
        historyId:historyId,
        username:username,
      }
  }).then(res=>{
      messages.value=res.data.data
      showSearch.value=false
  });
}


// 保存对话记录函数：能保存新对话和继续的历史对话
function save_conversation_result(question, answer){
  proxy.$axios({
    url:'/history/saveConversationResult',
    method:'post',
    headers: {
      Authorization: `Bearer ${sessionStorage.getItem('token')}`
    },
    data:JSON.stringify({
      question: question,
      answer: answer,
      username: username.value,
      parentId: currentChatId.value
    })
  }).then(res=>{
    // 如果当前的会话窗口id为0，则表示是新对话，需要更新当前会话窗口的id——更新为后端返回的historyId
    // 如果当前窗口id不为0，则表示是继续之前的对话，不需要更新当前窗口id——值=parentId即父节点的historyId
    if (currentChatId.value===0){
      currentChatId.value=res.data.data
    }

    // 新建对话，重新加载左侧历史记录列表；不新建则重新加载没变化
    query_history_menu()
  })
}


// 新建对话窗口函数
function newChat(){
  // 新建对话，重置当前会话窗口的id为0，聊天后保存时会根据后端返回的historyId更新为新的id
  currentChatId.value=0
  messages.value=[]  // 清空当前对话的消息数组——清空聊天记录
}


// 自动弹出输入框函数，不管
function popUpSearch(){
  // 打开搜索弹层（搜索过滤逻辑留给你实现）
  showSearch.value = true  // 控制搜索弹层显示与否
  searchKeyword.value = ''  // 每次打开弹窗，清空搜索框内容
  searchResultList.value = []  // 清空搜索结果列表

  // 让输入框自动获得焦点，光标直接出现在搜索框里
  nextTick(() => {
    searchInputRef.value?.focus?.()
  })
}


// 发送搜索请求（由输入内容自动触发）
function search_conversation_content(){
  // 获得纯问题文本
  const keyword = searchKeyword.value.trim()

  // 判断关键词是否为空，为空则不发送请求
  if (!keyword) {
    searchResultList.value = []
    return
  }

  proxy.$axios({
    url:'history/searchConversationContent',
    method:'get',
    headers: {
      Authorization: `Bearer ${sessionStorage.getItem('token')}`
    },
    params:{
      username:username.value,
      keyword:keyword,
    }
  }).then(res=>{
    searchResultList.value=res.data.data  // 取返回的列表
  });
}


// 输入时自动搜索（防抖，避免每个字都打接口），不管
let searchTimer = null
watch(searchKeyword, () => {
  if (!showSearch.value) return
  clearTimeout(searchTimer)
  searchTimer = setTimeout(() => {
    search_conversation_content()
  }, 300)
})


// 退出登录确认弹窗，不管
function confirm_logout(){
  ElMessageBox.confirm(
    '确定退出登录吗？',
    '退出登录确认',
    {
      confirmButtonText: '狠心退出',
      cancelButtonText: '善良取消',
      type: 'warning',
      confirmButtonClass: 'el-button--danger',
    }
  ).then(() => {
    // 退出登录逻辑留给后续实现
    logout()
  }).catch(() => {
    // 用户取消，不做处理
  })
}


// 删除的确认弹窗，不管
function confirm_delete_conversation_record(historyId){
  ElMessageBox.confirm(
    '确定删除该对话吗？删除后不可恢复！',
    '删除确认',
    {
      confirmButtonText: '狠心删除',
      cancelButtonText: '善良取消',
      type: 'warning',
      confirmButtonClass: 'el-button--danger',
    }
  ).then(() => {
    currentChatId.value = historyId
    delete_conversation_record()
  }).catch(() => {
    // 用户取消，不做处理
  })
}


// 删除对话记录函数
function delete_conversation_record(){
  proxy.$axios({
    url:'history/deleteConversationRecord',
    method:'delete',
    headers: {
      Authorization: `Bearer ${sessionStorage.getItem('token')}`
    },
    // data多用于Post、Put请求
    // params多用于Get、Delete请求
    params:{
      username: username.value,
      historyId: currentChatId.value,
    }
  }).then(res=>{
    let code=res.data.code
    if (code===200){
      ElMessage.success('删除成功')
      query_history_menu()  // 删除后重新加载左侧历史记录列表
      // 后续可以做一个删除子对话的逻辑
    }
    else{
      ElMessage.error('删除失败')
    }
  });
}


// 退出登录函数
function logout(){
  proxy.$axios({
    url: 'user/logout',
    method: 'post',
    headers: {
      Authorization: `Bearer ${sessionStorage.getItem('token')}`
    },
    data: JSON.stringify({
      user_id:sessionStorage.getItem('user_id')
    })  // 传会话缓存中的user_id
  }).then(res=>{
    if (res.data.code===200){
      ElMessage.success('退出登录成功，期待下次见面！(´▽`)ﾉ ')

      sessionStorage.removeItem('token')  // 清空缓存token
      sessionStorage.removeItem('user_id')  // 清空缓存用户
      sessionStorage.removeItem('username')
      sessionStorage.removeItem('role_name')

      // 延迟函数setTimeout(function, time)：延迟time ms，然后执行函数
      setTimeout(()=>{
        router.push('/')  // 路由跳转，参数为目标页面路径
      }, 1000)
    }
  });
}


// 置顶对话函数
function top_conversation_record() {
  proxy.$axios({
    url:'history/topConversationRecord',
    method:'put',  // put请求使用data传参，需要转换为json对象
    headers: {
      Authorization: `Bearer ${sessionStorage.getItem('token')}`
    },
    data:JSON.stringify({
      historyId: currentChatId.value,
      username: username.value,
    })
  }).then(res=>{
    if (res.data.code===200) {
      // ElMessage.success('置顶成功')  // 参考了其他置顶逻辑，一般不提示
      query_history_menu()  // 置顶后重新加载左侧历史记录列表
    }
    else{
      ElMessage.error('置顶失败')
    }
  });
}


// 取消置顶函数
function cancel_top_conversation_record(){
  proxy.$axios({
    url:'history/cancelTopConversationRecord',
    method:'put',  // put请求使用data传参，需要转换为json对象
    headers: {  // 设置请求头，用于携带token
      Authorization: `Bearer ${sessionStorage.getItem('token')}`
    },
    data:JSON.stringify({
      historyId: currentChatId.value,
      username: username.value,
    })
  }).then(res=>{
    if (res.data.code===200) {
      // ElMessage.success('取消置顶成功')  // 参考了其他置顶逻辑，一般不提示
      query_history_menu()  // 置顶后重新加载左侧历史记录列表
    }
    else{
      ElMessage.error('取消置顶失败')
    }
  });
}


// 开始行内重命名（标题处直接编辑），不管
function start_rename(item){
  currentChatId.value = item.historyId
  newTopic.value = item.title || ''
  renamingHistoryId.value = item.historyId
  nextTick(() => {
    const el = renameInputRef.value
    const input = Array.isArray(el) ? el[0] : el
    input?.focus?.()
    input?.select?.()
  })
}

// 取消行内重命名，不管
function cancel_rename(){
  renamingHistoryId.value = null
}

// 确认行内重命名并提交，不管
function confirm_rename(){
  if (renamingHistoryId.value == null) return
  const topic = (newTopic.value || '').trim()
  if (!topic) {
    cancel_rename()
    return
  }
  newTopic.value = topic
  renamingHistoryId.value = null
  rename_conversation_topic()
}

// 重命名对话主题函数
function rename_conversation_topic(){
  proxy.$axios({
    url:'history/renameConversationTopic',
    method: 'put',
    headers: {
      Authorization: `Bearer ${sessionStorage.getItem('token')}`
    },
    data: JSON.stringify({
      historyId: currentChatId.value,
      topic: newTopic.value,
      username: username.value,
    })
  }).then(res=>{
    if (res.data.code===200) {
      // ElMessage.success('重命名成功')  // 一般不提示
      // 重命名后刷新左侧历史记录列表
      query_history_menu()
    }
  });
}


/* --------------------------------------- */

// 是否置顶（兼容后端 isPinned / is_pinned），不管
function isPinnedItem(item){
  const v = item?.isPinned ?? item?.is_pinned
  return v === 1 || v === true || v === '1' || v === 'true'
}

// 获取置顶时间（兼容后端 pinnedTime / pinned_time / pinnedAt），不管
function getPinnedTimeValue(item){
  const t = item?.pinnedTime ?? item?.pinned_time ?? item?.pinnedAt ?? 0
  const ms = new Date(t).getTime()
  return Number.isNaN(ms) ? 0 : ms
}


// 挂载置顶请求（先写入当前 historyId，再调用已有函数），不管
function mount_top_conversation_record(historyId){
  currentChatId.value = historyId
  top_conversation_record()
}


// 挂载取消置顶请求，不管
function mount_cancel_top_conversation_record(historyId){
  currentChatId.value = historyId
  cancel_top_conversation_record()
}

/* --------------------------------------- */

// 挂载函数：会在页面加载后【自动】执行
onMounted(()=>{
  // 加载页面后【自动】执行的代码
  username.value=sessionStorage.getItem('username')

  // 【自动】查询左侧历史记录列表
  query_history_menu()
})


</script>





<!--*********************************************-->


<style scoped>
.chat-page {
  position: relative;
  display: flex;
  height: 100vh;
  width: 100%;
  background: #ffffff;
  color: #1f2329;
  overflow: hidden;
  font-family: "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif;
}

/* ===== 左侧栏 ===== */
.sidebar {
  width: 260px;
  flex-shrink: 0;
  display: flex;
  flex-direction: column;
  background: #f7f8fa;
  border-right: 1px solid #e5e6eb;
  overflow: hidden;
  transition:
    width 0.28s ease,
    border-color 0.28s ease,
    opacity 0.22s ease;
}

.sidebar-inner {
  width: 260px;
  min-width: 260px;
  height: 100%;
  display: flex;
  flex-direction: column;
  opacity: 1;
  transition: opacity 0.18s ease;
}

.is-sidebar-collapsed .sidebar {
  width: 0;
  border-right-color: transparent;
  opacity: 0;
  pointer-events: none;
}

.is-sidebar-collapsed .sidebar-inner {
  opacity: 0;
}

.sidebar-top {
  padding: 16px 14px 10px;
}

.brand-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 14px;
}

.brand {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 0 4px;
  min-width: 0;
}

.brand-mark {
  width: 32px;
  height: 32px;
  border-radius: 10px;
  object-fit: cover;
  display: block;
  flex-shrink: 0;
}

.brand-name {
  font-size: 16px;
  font-weight: 650;
  color: #1f2329;
  white-space: nowrap;
}

.brand-actions {
  display: flex;
  align-items: center;
  gap: 2px;
  flex-shrink: 0;
}

.icon-btn {
  width: 32px;
  height: 32px;
  border: none;
  background: transparent;
  color: #4e5969;
  border-radius: 8px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  padding: 0;
}

.icon-btn:hover {
  background: #e8eaed;
  color: #1f2329;
}

.dock-svg {
  width: 18px;
  height: 18px;
  display: block;
}

.new-chat-btn {
  width: 100%;
  height: 40px;
  border-color: #e5e6eb !important;
  background: #ffffff !important;
  color: #1f2329 !important;
  font-weight: 560;
}

.new-chat-btn:hover {
  border-color: #c9cdd4 !important;
  background: #f2f3f5 !important;
}

/* ===== 收起后左上角快捷栏 ===== */
.collapsed-dock {
  position: absolute;
  top: 14px;
  left: 14px;
  z-index: 20;
  display: flex;
  align-items: center;
  gap: 10px;
  opacity: 0;
  transform: translateY(-6px) scale(0.96);
  pointer-events: none;
  transition:
    opacity 0.22s ease 0.08s,
    transform 0.28s ease 0.08s;
}

.is-sidebar-collapsed .collapsed-dock {
  opacity: 1;
  transform: translateY(0) scale(1);
  pointer-events: auto;
}

.collapsed-logo {
  width: 36px;
  height: 36px;
  border-radius: 10px;
  object-fit: cover;
  display: block;
  background: #ffffff;
  border: 1px solid #e5e6eb;
}

.collapsed-pill {
  display: flex;
  align-items: center;
  gap: 2px;
  padding: 4px;
  border-radius: 999px;
  background: #ffffff;
  border: 1px solid #e5e6eb;
  box-shadow: 0 2px 10px rgba(31, 35, 41, 0.08);
}

.dock-btn {
  width: 36px;
  height: 36px;
  border: none;
  background: transparent;
  color: #4e5969;
  border-radius: 999px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  padding: 0;
}

.dock-btn:hover {
  background: #f2f3f5;
  color: #1f2329;
}

.history-scroll {
  flex: 1;
  padding: 4px 10px 12px;
  min-height: 0;
}

.history-list {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.history-group {
  display: flex;
  flex-direction: column;
  gap: 4px;
  margin-bottom: 10px;
}

.history-date {
  padding: 6px 10px 2px;
  font-size: 12px;
  color: #86909c;
}

.history-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 12px;
  border-radius: 10px;
  color: #4e5969;
  cursor: pointer;
  border: 1px solid transparent;
  transition:
    background-color 0.18s ease,
    border-color 0.18s ease,
    box-shadow 0.18s ease,
    transform 0.18s ease,
    color 0.18s ease;
}

.history-item:hover {
  background: #e8eaed;
  border-color: #dfe1e6;
  box-shadow: 0 2px 8px rgba(31, 35, 41, 0.06);
  transform: translateY(-1px);
  color: #1f2329;
}

.history-item:active {
  transform: translateY(0);
  box-shadow: none;
}

.history-item.active {
  background: #e8eaed;
  color: #1f2329;
  border-color: #d0d3d9;
}

.history-item.is-renaming {
  background: #fff;
  border-color: #4a7dff;
  box-shadow: 0 0 0 1px rgba(74, 125, 255, 0.2);
  transform: none;
  cursor: default;
}

.history-item.is-renaming:hover {
  background: #fff;
  border-color: #4a7dff;
  box-shadow: 0 0 0 1px rgba(74, 125, 255, 0.2);
  transform: none;
}

.history-icon {
  flex-shrink: 0;
  color: #86909c;
  transition: color 0.18s ease;
}

.history-item:hover .history-icon,
.history-item.active .history-icon {
  color: #1f2329;
}

.history-content {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.history-title {
  font-size: 14px;
  line-height: 1.4;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.history-title-input {
  width: 100%;
  margin: 0;
  padding: 0;
  border: none;
  outline: none;
  background: transparent;
  font-size: 14px;
  line-height: 1.4;
  color: #1f2329;
  font-weight: 560;
}

.history-item:hover .history-title,
.history-item.active .history-title {
  font-weight: 560;
}

.history-time {
  font-size: 12px;
  color: #86909c;
  line-height: 1.3;
  transition: color 0.18s ease;
}

.history-item:hover .history-time {
  color: #6b7280;
}

.history-more {
  flex-shrink: 0;
  color: #c0c4cc;
  opacity: 0;
  cursor: pointer;
  border-radius: 6px;
  padding: 2px;
  transition:
    opacity 0.18s ease,
    color 0.18s ease,
    background-color 0.18s ease;
}

.history-item:hover .history-more,
.history-item.active .history-more {
  opacity: 1;
}

.history-more:hover {
  color: #1f2329;
  background: #dfe1e6;
}

.sidebar-footer {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px 14px;
  border-top: 1px solid #e5e6eb;
  background: #f7f8fa;
}

.user-avatar {
  background: #1f2329;
  color: #fff;
  font-size: 14px;
  font-weight: 650;
  flex-shrink: 0;
}

.user-meta {
  flex: 1;
  min-width: 0;
}

.user-name {
  font-size: 14px;
  font-weight: 600;
  color: #1f2329;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.user-desc {
  font-size: 12px;
  color: #86909c;
}

.more-btn {
  color: #86909c !important;
  font-size: 18px;
  padding: 4px 8px !important;
}

/* ===== 右侧主区 ===== */
.main-panel {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  background: #ffffff;
}

.main-panel.is-empty {
  align-items: center;
  justify-content: center;
  padding: 24px;
}

/* ===== 初始欢迎态 ===== */
.welcome-center {
  width: 100%;
  max-width: 740px;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.welcome-hero {
  text-align: center;
  margin-bottom: 28px;
}

.welcome-logo {
  width: 48px;
  height: 48px;
  margin: 0 auto 16px;
  border-radius: 14px;
  object-fit: cover;
  display: block;
}

.welcome-title {
  margin: 0 0 10px;
  font-size: 28px;
  font-weight: 650;
  color: #1f2329;
  letter-spacing: 0.02em;
}

.welcome-desc {
  margin: 0;
  font-size: 14px;
  color: #86909c;
  line-height: 1.6;
}

.suggest-list {
  width: 100%;
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
  margin-bottom: 20px;
}

.suggest-chip {
  text-align: left;
  padding: 12px 14px;
  border: 1px solid #e5e6eb;
  border-radius: 12px;
  background: #ffffff;
  color: #4e5969;
  font-size: 13px;
  line-height: 1.45;
  cursor: pointer;
  font-family: inherit;
}

.suggest-chip:hover {
  background: #f7f8fa;
  border-color: #c9cdd4;
  color: #1f2329;
}

.welcome-composer {
  width: 100%;
}

.welcome-footnote {
  margin: 14px 0 0;
  font-size: 12px;
  color: #c0c4cc;
}

.messages-wrap {
  flex: 1;
  min-height: 0;
}

.messages-scroll {
  height: 100%;
}

.messages-inner {
  max-width: 820px;
  margin: 0 auto;
  padding: 28px 24px 12px;
}

.message-row {
  display: flex;
  gap: 12px;
  margin-bottom: 22px;
  align-items: flex-start;
}

.message-row.is-user {
  flex-direction: row-reverse;
}

.message-avatar {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  font-weight: 650;
  overflow: hidden;
}

.ai-avatar-img {
  width: 100%;
  height: 100%;
  object-fit: contain;
  display: block;
  background: #ffffff;
}

.is-assistant .message-avatar {
  background: #ffffff;
  color: #1f2329;
  border: 1px solid #e5e6eb;
  padding: 2px;
}

.is-user .message-avatar {
  background: #1f2329;
  color: #ffffff;
}

.message-bubble {
  max-width: min(680px, calc(100% - 56px));
  padding: 12px 16px;
  border-radius: 14px;
  line-height: 1.65;
  font-size: 15px;
  white-space: pre-wrap;
  word-break: break-word;
}

.is-assistant .message-bubble {
  background: #f7f8fa;
  color: #1f2329;
  border: 1px solid #eef0f3;
}

.is-user .message-bubble {
  background: #1f2329;
  color: #ffffff;
}

/* ===== 底部输入区 ===== */
.composer-wrap {
  padding: 8px 24px 24px;
  background: #ffffff;
  border-top: 1px solid #f0f1f3;
}

.composer {
  max-width: 820px;
  margin: 0 auto;
  border: 1px solid #e5e6eb;
  border-radius: 18px;
  background: #ffffff;
  padding: 12px 12px 10px;
  box-shadow: 0 2px 8px rgba(31, 35, 41, 0.04);
}

.composer-input :deep(.el-textarea__inner) {
  box-shadow: none !important;
  border: none !important;
  padding: 4px 8px;
  background: transparent;
  font-size: 15px;
  line-height: 1.6;
  color: #1f2329;
}

.composer-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 4px 4px 2px;
}

.composer-hint {
  font-size: 12px;
  color: #c0c4cc;
}

.composer-footer :deep(.el-button--primary) {
  --el-button-bg-color: #1f2329;
  --el-button-border-color: #1f2329;
  --el-button-hover-bg-color: #4e5969;
  --el-button-hover-border-color: #4e5969;
  --el-button-active-bg-color: #1f2329;
  --el-button-active-border-color: #1f2329;
  --el-button-disabled-bg-color: #c9cdd4;
  --el-button-disabled-border-color: #c9cdd4;
}

/* ===== 搜索弹层 ===== */
.search-overlay {
  position: fixed;
  inset: 0;
  z-index: 1000;
  background: rgba(15, 23, 42, 0.45);
  display: flex;
  justify-content: center;
  align-items: flex-start;
  padding-top: 14vh;
}

.search-panel {
  width: min(560px, calc(100% - 32px));
}

/* 搜索弹层进出场动画 */
.search-fade-enter-active,
.search-fade-leave-active {
  transition: opacity 0.22s ease;
}

.search-fade-enter-active .search-panel,
.search-fade-leave-active .search-panel {
  transition: opacity 0.22s ease, transform 0.28s ease;
}

.search-fade-enter-from,
.search-fade-leave-to {
  opacity: 0;
}

.search-fade-enter-from .search-panel,
.search-fade-leave-to .search-panel {
  opacity: 0;
  transform: translateY(-12px) scale(0.98);
}

.search-fade-enter-to .search-panel,
.search-fade-leave-from .search-panel {
  opacity: 1;
  transform: translateY(0) scale(1);
}

.search-bar {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px 16px;
  border-radius: 999px;
  background: #ffffff;
  border: 1px solid #e5e6eb;
  box-shadow: 0 12px 40px rgba(15, 23, 42, 0.18);
}

.search-bar-icon {
  color: #86909c;
  flex-shrink: 0;
}

.search-input {
  flex: 1;
  min-width: 0;
  border: none;
  outline: none;
  background: transparent;
  font-size: 15px;
  color: #1f2329;
  font-family: inherit;
}

.search-input::placeholder {
  color: #c0c4cc;
}

.search-close {
  width: 28px;
  height: 28px;
  border: none;
  border-radius: 50%;
  background: transparent;
  color: #86909c;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  padding: 0;
  flex-shrink: 0;
}

.search-close:hover {
  background: #f2f3f5;
  color: #1f2329;
}

.search-result-placeholder {
  margin-top: 12px;
  padding: 16px 18px;
  border-radius: 14px;
  background: #ffffff;
  border: 1px solid #e5e6eb;
  color: #86909c;
  font-size: 13px;
  box-shadow: 0 8px 24px rgba(15, 23, 42, 0.08);
}

.search-result-box {
  margin-top: 12px;
}

.search-result-list {
  max-height: 50vh;
  overflow-y: auto;
  border-radius: 14px;
  background: #ffffff;
  border: 1px solid #e5e6eb;
  box-shadow: 0 8px 24px rgba(15, 23, 42, 0.08);
  padding: 6px 0;
}

.search-result-item {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  padding: 12px 16px;
  cursor: pointer;
  transition: background-color 0.15s ease;
}

.search-result-item:hover {
  background: #f7f8fa;
}

.search-result-icon {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f2f3f5;
  color: #4e5969;
  border: 1px solid #e5e6eb;
}

.search-result-body {
  flex: 1;
  min-width: 0;
}

.search-result-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 4px;
}

.search-result-q {
  flex: 1;
  min-width: 0;
  font-size: 15px;
  font-weight: 600;
  color: #1f2329;
  line-height: 1.4;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.search-result-time {
  flex-shrink: 0;
  font-size: 12px;
  color: #86909c;
  line-height: 1.2;
}

.search-result-a {
  font-size: 13px;
  color: #86909c;
  line-height: 1.4;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

@media (max-width: 768px) {
  .sidebar {
    width: 72px;
  }

  .sidebar-inner {
    width: 72px;
    min-width: 72px;
  }

  .is-sidebar-collapsed .sidebar {
    width: 0;
  }

  .brand-name,
  .history-content,
  .history-more,
  .user-meta,
  .new-chat-btn span {
    display: none;
  }

  .new-chat-btn {
    padding: 0;
  }

  .messages-inner,
  .composer {
    max-width: 100%;
  }

  .welcome-title {
    font-size: 22px;
  }

  .suggest-list {
    grid-template-columns: 1fr;
  }
}
</style>

<style>
/* 历史记录「更多」弹层（teleport 到 body，需非 scoped） */
.history-more-popper.el-popover.el-popper {
  padding: 6px;
  border-radius: 14px;
  border: 1px solid #e5e6eb;
  background: #ffffff;
  box-shadow: 0 8px 24px rgba(31, 35, 41, 0.12);
}

.history-more-popper .history-menu {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.history-more-popper .history-menu-item {
  display: flex;
  align-items: center;
  gap: 10px;
  width: 100%;
  border: none;
  background: transparent;
  color: #1f2329;
  font-size: 13px;
  line-height: 1.2;
  padding: 10px 12px;
  border-radius: 10px;
  cursor: pointer;
  font-family: inherit;
  text-align: left;
}

.history-more-popper .history-menu-item:hover {
  background: #f2f3f5;
}

.history-more-popper .history-menu-item.is-danger {
  color: #f53f3f;
}

.history-more-popper .history-menu-item.is-danger:hover {
  background: #ffece8;
}

/* 底部个人「更多」弹层（向上弹出） */
.user-more-popper.el-popover.el-popper {
  padding: 6px;
  border-radius: 14px;
  border: 1px solid #e5e6eb;
  background: #ffffff;
  box-shadow: 0 8px 24px rgba(31, 35, 41, 0.12);
}

.user-more-popper .user-menu {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.user-more-popper .user-menu-item {
  display: flex;
  align-items: center;
  gap: 10px;
  width: 100%;
  border: none;
  background: transparent;
  color: #1f2329;
  font-size: 13px;
  line-height: 1.2;
  padding: 10px 12px;
  border-radius: 10px;
  cursor: pointer;
  font-family: inherit;
  text-align: left;
}

.user-more-popper .user-menu-item:hover {
  background: #f2f3f5;
}

.user-more-popper .user-menu-item.is-danger {
  color: #f53f3f;
}

.user-more-popper .user-menu-item.is-danger:hover {
  background: #ffece8;
}
</style>
