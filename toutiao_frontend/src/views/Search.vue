<template>
  <div class="search-page">
    <van-nav-bar title="搜索" left-arrow @click-left="router.back()" fixed />
    <div class="search-box">
      <van-search
        v-model="keyword"
        placeholder="搜索新闻标题、简介或内容"
        show-action
        @search="doSearch"
        @cancel="router.back()"
      />
    </div>

    <div class="search-body">
      <div v-if="!searched">
        <div class="section" v-if="hotList.length">
          <h3>热搜榜</h3>
          <div class="tags">
            <van-tag v-for="h in hotList" :key="h.keyword" plain type="primary" size="medium" @click="searchWith(h.keyword)">
              {{ h.keyword }} <span v-if="h.count > 1">({{ h.count }})</span>
            </van-tag>
          </div>
        </div>
        <div class="section" v-if="historyList.length">
          <h3>
            搜索历史
            <van-icon name="delete-o" @click="clearHistory" />
          </h3>
          <div class="tags">
            <van-tag v-for="kw in historyList" :key="kw" plain size="medium" @click="searchWith(kw)">{{ kw }}</van-tag>
          </div>
        </div>
      </div>

      <div v-else>
        <van-empty v-if="!loading && !results.length" description="没有找到相关新闻" />
        <van-list v-model:loading="loading" :finished="!hasMore" finished-text="没有更多了" @load="loadMore">
          <news-item v-for="item in results" :key="item.id" :news="item" />
        </van-list>
      </div>
    </div>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import http from '../utils/http'
import { useUserStore } from '../store/user'
import NewsItem from '../components/NewsItem.vue'

const router = useRouter()
const userStore = useUserStore()
const keyword = ref('')
const searched = ref(false)
const results = ref([])
const total = ref(0)
const hasMore = ref(false)
const loading = ref(false)
const page = ref(1)
const hotList = ref([])
const historyList = ref([])

async function fetchHot() {
  const res = await http.get('/search/hot')
  if (res.data?.code === 200) hotList.value = res.data.data.list
}

async function fetchHistory() {
  if (!userStore.getLoginStatus) return
  const res = await http.get('/search/history')
  if (res.data?.code === 200) historyList.value = res.data.data.list
}

async function clearHistory() {
  await http.delete('/search/history')
  historyList.value = []
}

async function doSearch() {
  const kw = keyword.value.trim()
  if (!kw) return
  page.value = 1
  results.value = []
  searched.value = true
  loading.value = true
  try {
    const res = await http.get('/search', { params: { keyword: kw, page: 1, pageSize: 10 } })
    if (res.data?.code === 200) {
      results.value = res.data.data.list
      total.value = res.data.data.total
      hasMore.value = res.data.data.hasMore
      fetchHistory()
      fetchHot()
    }
  } finally {
    loading.value = false
  }
}

async function loadMore() {
  if (!hasMore.value || loading.value) return
  loading.value = true
  try {
    page.value += 1
    const res = await http.get('/search', { params: { keyword: keyword.value.trim(), page: page.value, pageSize: 10 } })
    if (res.data?.code === 200) {
      results.value = [...results.value, ...res.data.data.list]
      hasMore.value = res.data.data.hasMore
    }
  } finally {
    loading.value = false
  }
}

function searchWith(kw) {
  keyword.value = kw
  doSearch()
}

onMounted(() => {
  fetchHot()
  fetchHistory()
})
</script>

<style scoped>
.search-page { padding-top: 46px; padding-bottom: 50px; min-height: 100vh; background: #f7f8fa; }
.search-box { position: sticky; top: 46px; z-index: 10; }
.search-body { padding: 10px 0; }
.section { background: #fff; margin: 10px; padding: 14px; border-radius: 8px; }
.section h3 { display: flex; justify-content: space-between; align-items: center; font-size: 16px; margin: 0 0 12px; }
.tags { display: flex; flex-wrap: wrap; gap: 10px; }
:deep(.van-tag) { cursor: pointer; padding: 6px 10px; }
</style>



