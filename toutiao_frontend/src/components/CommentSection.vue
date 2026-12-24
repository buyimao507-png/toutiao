<template>
  <div class="comment-section">
    <h3>评论 ({{ total }})</h3>

    <div class="comment-editor" v-if="userStore.getLoginStatus">
      <van-field
        v-model="content"
        rows="2"
        autosize
        type="textarea"
        maxlength="1000"
        show-word-limit
        placeholder="发表你的看法..."
      />
      <van-button size="small" type="primary" :loading="submitting" @click="submit">发布</van-button>
    </div>
    <van-empty v-else description="登录后参与评论" image="search">
      <van-button size="small" type="primary" @click="router.push('/login')">去登录</van-button>
    </van-empty>

    <van-list v-model:loading="loading" :finished="!hasMore" @load="loadComments">
      <div class="comment-item" v-for="c in comments" :key="c.id">
        <van-image round width="32" height="32" :src="c.avatar || defaultAvatar" />
        <div class="comment-body">
          <div class="comment-head">
            <span class="username">{{ c.username }}</span>
            <span class="time">{{ formatRelativeTime(c.createdAt) }}</span>
          </div>
          <div class="comment-content">{{ c.content }}</div>
          <div class="comment-actions">
            <span @click="toggleLike(c)">
              <van-icon :name="c.liked ? 'like' : 'like-o'" :color="c.liked ? '#1989fa' : ''" /> {{ c.likes }}
            </span>
            <span @click="replyTo(c)">回复</span>
            <span v-if="userStore.getLoginStatus && c.userId === userStore.userInfo?.id" @click="remove(c)">删除</span>
          </div>
        </div>
      </div>
    </van-list>
    <van-empty v-if="!loading && !comments.length" description="暂无评论" />
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { showToast } from 'vant'
import http from '../utils/http'
import { useUserStore } from '../store/user'
import { formatRelativeTime } from '../utils/format'

const props = defineProps({ newsId: { type: Number, required: true } })
const router = useRouter()
const userStore = useUserStore()

const comments = ref([])
const total = ref(0)
const hasMore = ref(true)
const loading = ref(false)
const submitting = ref(false)
const content = ref('')
const parentId = ref(null)
const defaultAvatar = 'https://fastly.jsdelivr.net/npm/@vant/assets/cat.jpeg'

async function loadComments() {
  loading.value = true
  try {
    const page = Math.floor(comments.value.length / 20) + 1
    const res = await http.get('/comment/list', { params: { newsId: props.newsId, page, pageSize: 20 } })
    if (res.data?.code === 200) {
      comments.value = [...comments.value, ...res.data.data.list]
      total.value = res.data.data.total
      hasMore.value = res.data.data.hasMore
    }
  } finally {
    loading.value = false
  }
}

async function submit() {
  if (!content.value.trim()) return
  submitting.value = true
  try {
    const res = await http.post('/comment/add', {
      newsId: props.newsId,
      content: content.value.trim(),
      parentId: parentId.value
    })
    if (res.data?.code === 200) {
      comments.value.unshift(res.data.data)
      total.value += 1
      content.value = ''
      parentId.value = null
      showToast('评论成功')
    }
  } finally {
    submitting.value = false
  }
}

function replyTo(c) {
  if (!userStore.getLoginStatus) {
    router.push('/login')
    return
  }
  parentId.value = c.id
  content.value = `回复 @${c.username}: `
}

async function toggleLike(c) {
  if (!userStore.getLoginStatus) {
    router.push('/login')
    return
  }
  const res = await http.post(`/comment/like/${c.id}`)
  if (res.data?.code === 200) {
    c.liked = res.data.data.liked
    c.likes = res.data.data.likes
  }
}

async function remove(c) {
  const res = await http.delete(`/comment/delete/${c.id}`)
  if (res.data?.code === 200) {
    comments.value = comments.value.filter(item => item.id !== c.id)
    total.value = Math.max(0, total.value - 1)
    showToast('已删除')
  }
}

watch(() => props.newsId, () => {
  comments.value = []
  total.value = 0
  hasMore.value = true
  loadComments()
}, { immediate: true })
</script>

<style scoped>
.comment-section {
  margin-top: 24px;
  padding-top: 16px;
  border-top: 8px solid #f5f5f5;
}
.comment-section h3 { font-size: 18px; margin: 0 0 12px; }
.comment-editor { margin-bottom: 16px; }
.comment-editor .van-button { margin-top: 8px; }
.comment-item { display: flex; gap: 10px; padding: 10px 0; border-bottom: 1px solid #f2f2f2; }
.comment-body { flex: 1; min-width: 0; }
.comment-head { display: flex; justify-content: space-between; font-size: 12px; color: #999; }
.username { font-weight: 500; color: #333; }
.comment-content { margin: 6px 0; font-size: 14px; line-height: 1.5; word-break: break-word; }
.comment-actions { display: flex; gap: 18px; font-size: 12px; color: #888; }
.comment-actions span { cursor: pointer; }
</style>



