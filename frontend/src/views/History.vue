<template>
  <div class="history-container">
    <van-nav-bar
      title="浏览历史"
      left-text="返回"
      left-arrow
      @click-left="router.back()"
      right-text="清空"
      @click-right="onClickClear"
      fixed
    />

    <van-list
      v-if="historyStore.getHistory.length"
      v-model:loading="historyStore.loading"
      :finished="!historyStore.hasMore"
      finished-text="没有更多了"
      @load="onLoadMore"
    >
      <div class="history-item" v-for="item in historyStore.getHistory" :key="item.historyId || item.id">
        <van-cell @click="router.push(`/news/detail/${item.id}`)" :border="false">
          <template #title>
            <div class="news-item">
              <div class="news-image" v-if="item.image">
                <img :src="item.image" :alt="item.title" loading="lazy">
              </div>
              <div class="news-info">
                <div class="news-title">{{ item.title }}</div>
                <div class="news-meta">
                  <span>{{ item.author || '未知来源' }}</span>
                  <span>{{ formatDateTime(item.publishTime || item.publishedTime, false) }}</span>
                  <span>浏览: {{ formatDateTime(item.viewTime) }}</span>
                </div>
              </div>
            </div>
          </template>
        </van-cell>
        <van-button class="delete-btn" type="danger" size="mini" icon="cross" @click="confirmDelete(item)" />
      </div>
    </van-list>

    <van-empty v-else-if="!historyStore.loading" description="暂无浏览历史" />
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { showDialog, showToast } from 'vant'
import { useHistoryStore } from '../store/modules/history'
import { formatDateTime } from '../utils/format'

const router = useRouter()
const historyStore = useHistoryStore()

async function confirmDelete(item) {
  try {
    await showDialog({ title: '提示', message: '确定要删除这条浏览记录吗？', showCancelButton: true })
    // 有 historyId 用历史主键，本地记录则用新闻 id
    const result = await historyStore.removeHistoryApi(item.historyId ?? item.id, item.id)
    if (result.success) showToast('已删除')
    else showToast(result.message || '删除失败')
  } catch {
    // 取消删除
  }
}

async function onClickClear() {
  try {
    await showDialog({ title: '提示', message: '确定要清空所有浏览历史吗？', showCancelButton: true })
    const result = await historyStore.clearHistoryApi()
    if (result.success) showToast('已清空浏览历史')
    else showToast(result.message || '清空失败')
  } catch {
    // 取消清空
  }
}

function onLoadMore() {
  if (historyStore.hasMore) historyStore.loadMoreHistory()
}

onMounted(() => historyStore.getHistoryListApi())
</script>

<style scoped>
.history-container { padding-top: 46px; padding-bottom: 50px; background-color: #f7f8fa; min-height: 100vh; }
.history-item { position: relative; margin: 10px; background-color: #fff; border-radius: 8px; overflow: hidden; }
.news-item { display: flex; padding: 10px 0; }
.news-image { width: 120px; height: 80px; margin-right: 12px; flex-shrink: 0; }
.news-image img { width: 100%; height: 100%; object-fit: cover; border-radius: 4px; }
.news-info { flex: 1; display: flex; flex-direction: column; justify-content: space-between; }
.news-title { font-size: 16px; font-weight: bold; line-height: 1.4; margin-bottom: 8px; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; text-overflow: ellipsis; }
.news-meta { font-size: 12px; color: #999; display: flex; flex-wrap: wrap; gap: 10px; }
.delete-btn { position: absolute; top: 50%; right: 10px; transform: translateY(-50%); z-index: 10; width: 24px; height: 24px; padding: 0; border-radius: 50%; }
</style>

