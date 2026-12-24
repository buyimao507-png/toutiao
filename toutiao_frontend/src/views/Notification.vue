<template>
  <div class="notification-page">
    <van-nav-bar
      title="消息通知"
      left-arrow
      @click-left="router.back()"
      right-text="全部已读"
      @click-right="markAllRead"
      fixed
    />

    <van-list v-model:loading="loading" :finished="!hasMore" @load="loadMore">
      <van-cell v-for="n in list" :key="n.id" :label="formatDateTime(n.createdAt)">
        <template #title>
          <span :class="{ unread: !n.isRead }">{{ n.title }}</span>
          <van-tag v-if="!n.isRead" type="danger" plain style="margin-left: 6px">未读</van-tag>
        </template>
        <template #value>
          <div class="notify-content">{{ n.content }}</div>
        </template>
        <template #right-icon>
          <van-button v-if="!n.isRead" size="mini" plain type="primary" @click.stop="markOne(n.id)">已读</van-button>
        </template>
      </van-cell>
    </van-list>
    <van-empty v-if="!loading && !list.length" description="暂无消息通知" />
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { showToast } from 'vant'
import http from '../utils/http'
import { formatDateTime } from '../utils/format'

const router = useRouter()
const list = ref([])
const hasMore = ref(false)
const loading = ref(false)
const page = ref(1)

async function fetchList(append = false) {
  loading.value = true
  try {
    const res = await http.get('/notification/list', { params: { page: page.value, pageSize: 20 } })
    if (res.data?.code === 200) {
      list.value = append ? [...list.value, ...res.data.data.list] : res.data.data.list
      hasMore.value = res.data.data.hasMore
    }
  } finally {
    loading.value = false
  }
}

async function markOne(id) {
  const res = await http.post('/notification/read', { params: { id } })
  if (res.data?.code === 200) {
    const item = list.value.find(n => n.id === id)
    if (item) item.isRead = true
  }
}

async function markAllRead() {
  const res = await http.post('/notification/read')
  if (res.data?.code === 200) {
    list.value.forEach(n => { n.isRead = true })
    showToast('已全部标记为已读')
  }
}

function loadMore() {
  if (!hasMore.value || loading.value) return
  page.value += 1
  fetchList(true)
}

onMounted(() => fetchList())
</script>

<style scoped>
.notification-page { padding-top: 46px; padding-bottom: 50px; min-height: 100vh; background: #f7f8fa; }
.unread { font-weight: bold; }
.notify-content { font-size: 12px; color: #666; max-width: 180px; text-align: right; }
</style>



