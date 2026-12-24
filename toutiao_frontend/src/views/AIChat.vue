<template>
  <div class="ai-chat-container">
    <van-nav-bar title="AI问答" fixed />

    <div class="chat-content">
      <div class="messages-container" ref="messagesContainer">
        <div
          v-for="(message, index) in messages"
          :key="index"
          :class="['message', message.role === 'user' ? 'user-message' : 'ai-message']"
        >
          <div class="message-content">
            <div v-if="message.role === 'assistant' && message.content === ''" class="typing-indicator">
              <span></span><span></span><span></span>
            </div>
            <div v-else-if="message.role === 'assistant'" v-html="formatMessage(message.content)"></div>
            <div v-else>{{ message.content }}</div>
          </div>
        </div>
      </div>

      <div class="input-container">
        <van-field
          v-model="userInput"
          rows="1"
          autosize
          type="textarea"
          placeholder="请输入问题...（Enter 发送，Shift+Enter 换行）"
          class="chat-input"
          @keydown.enter.exact="onEnter"
        />
        <van-button
          v-if="isLoading"
          type="default"
          class="send-button"
          @click="abortChat"
        >
          停止
        </van-button>
        <van-button
          v-else
          type="primary"
          class="send-button"
          :disabled="!userInput.trim()"
          @click="sendMessage"
        >
          发送
        </van-button>
      </div>
    </div>

    <tab-bar />
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick, watch } from 'vue'
import TabBar from '../components/TabBar.vue'
import { showToast } from 'vant'
import * as marked from 'marked'
import DOMPurify from 'dompurify'
import http from '../utils/http'

const messages = ref([{ role: 'assistant', content: '你好！我是AI助手，有什么可以帮助你的吗？' }])
const userInput = ref('')
const messagesContainer = ref(null)
const isLoading = ref(false)
let controller = null

const formatMessage = (content) => DOMPurify.sanitize(marked.parse(content || ''))

function onEnter(event) {
  if (event.isComposing || event.shiftKey) return
  event.preventDefault()
  sendMessage()
}

function abortChat() {
  controller?.abort()
  controller = null
  isLoading.value = false
}

async function sendMessage() {
  const question = userInput.value.trim()
  if (!question || isLoading.value) return
  userInput.value = ''
  messages.value.push({ role: 'user', content: question })
  messages.value.push({ role: 'assistant', content: '' })
  isLoading.value = true
  controller = new AbortController()

  try {
    const reader = await fetch(`${http.defaults.baseURL}/ai/chat`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Authorization: http.defaults.headers.common.Authorization || '' },
      body: JSON.stringify({ message: question }),
      signal: controller.signal
    }).then(async (res) => {
      if (!res.ok) {
        const err = await res.json().catch(() => ({}))
        throw new Error(err.message || `HTTP ${res.status}`)
      }
      return res.body.getReader()
    })

    const decoder = new TextDecoder()
    let buffer = ''
    let answer = ''
    while (true) {
      const { done, value } = await reader.read()
      if (done) break
      buffer += decoder.decode(value, { stream: true })
      const lines = buffer.split('\n')
      buffer = lines.pop() || ''
      for (const line of lines) {
        if (!line.startsWith('data:')) continue
        const data = line.slice(5).trim()
        if (data === '[DONE]') continue
        try {
          const json = JSON.parse(data)
          if (json.error) throw new Error(json.error)
          if (json.delta) {
            answer += json.delta
            messages.value[messages.value.length - 1].content = answer
            await nextTick()
            scrollToBottom()
          }
        } catch (e) {
          if (e.message && !e.message.includes('JSON')) throw e
        }
      }
    }
    if (!answer) messages.value[messages.value.length - 1].content = '抱歉，未收到回复，请稍后再试。'
  } catch (error) {
    if (error.name === 'AbortError') {
      const last = messages.value[messages.value.length - 1]
      if (!last.content) last.content = '已停止生成'
    } else {
      messages.value[messages.value.length - 1].content = `请求失败：${error.message || '请稍后重试'}`
      showToast(error.message || 'AI 请求失败')
    }
  } finally {
    isLoading.value = false
    controller = null
    await nextTick()
    scrollToBottom()
  }
}

const scrollToBottom = () => {
  if (messagesContainer.value) messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
}

watch(messages, () => nextTick(scrollToBottom), { deep: true })

onMounted(async () => {
  scrollToBottom()
  try {
    const res = await http.get('/ai/history', { params: { limit: 20 } })
    if (res.data?.code === 200 && res.data.data.list.length) {
      messages.value = [
        { role: 'assistant', content: '你好！我是AI助手，有什么可以帮助你的吗？' },
        ...res.data.data.list.flatMap(item => [
          { role: 'user', content: item.message },
          { role: 'assistant', content: item.response }
        ])
      ]
    }
  } catch {
    // 历史加载失败不影响对话
  }
})
</script>

<style scoped>
.ai-chat-container { display: flex; flex-direction: column; height: 100vh; padding-top: 46px; padding-bottom: 50px; box-sizing: border-box; }
.chat-content { flex: 1; display: flex; flex-direction: column; overflow: hidden; }
.messages-container { flex: 1; overflow-y: auto; padding: 10px; }
.message { margin-bottom: 10px; max-width: 80%; }
.user-message { margin-left: auto; }
.ai-message { margin-right: auto; }
.message-content { padding: 10px; border-radius: 10px; word-break: break-word; }
.user-message .message-content { background-color: #007aff; color: white; }
.ai-message .message-content { background-color: #f2f2f2; color: #333; }
.input-container { display: flex; padding: 10px; border-top: 1px solid #eee; background-color: #fff; }
.chat-input { flex: 1; margin-right: 10px; }
.send-button { align-self: flex-end; }
.typing-indicator { display: flex; padding: 5px; }
.typing-indicator span { height: 8px; width: 8px; background-color: #999; border-radius: 50%; margin: 0 2px; display: inline-block; animation: bounce 1.5s infinite ease-in-out; }
.typing-indicator span:nth-child(2) { animation-delay: 0.2s; }
.typing-indicator span:nth-child(3) { animation-delay: 0.4s; }
@keyframes bounce { 0%, 60%, 100% { transform: translateY(0); } 30% { transform: translateY(-5px); } }
:deep(pre) { background-color: #f0f0f0; padding: 10px; border-radius: 4px; overflow-x: auto; }
:deep(code) { font-family: monospace; background-color: #f0f0f0; padding: 2px 4px; border-radius: 4px; }
:deep(p) { margin: 8px 0; }
:deep(ul), :deep(ol) { padding-left: 20px; }
:deep(a) { color: #1989fa; text-decoration: none; }
</style>



