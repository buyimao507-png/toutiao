<template>
  <div class="news-detail">
    <van-nav-bar title="新闻详情" left-text="返回" left-arrow @click-left="onClickLeft" fixed />

    <div class="detail-content" v-if="newsStore.newsDetail">
      <div class="title-container">
        <h1 class="title">{{ newsStore.newsDetail.title }}</h1>
        <van-button
          class="favorite-btn"
          :icon="isFavorite ? 'star' : 'star-o'"
          :class="{ 'is-favorite': isFavorite }"
          @click="toggleFavorite"
        />
      </div>

      <div class="info">
        <span>{{ newsStore.newsDetail.author || '未知来源' }}</span>
        <span>{{ formatDateTime(newsStore.newsDetail.publishTime) }}</span>
        <span>{{ newsStore.newsDetail.views || 0 }} 阅读</span>
      </div>

      <div class="cover" v-if="newsStore.newsDetail.image">
        <img :src="newsStore.newsDetail.image" :alt="newsStore.newsDetail.title">
      </div>

      <div class="content">
        <p v-for="(paragraph, index) in contentParagraphs" :key="index">{{ paragraph }}</p>
      </div>

      <div class="related-news" v-if="newsStore.newsDetail.relatedNews?.length">
        <h3>相关推荐</h3>
        <div class="related-list">
          <div class="related-item" v-for="item in newsStore.newsDetail.relatedNews" :key="item.id" @click="goToRelatedNews(item.id)">
            <div class="related-image" v-if="item.image"><img :src="item.image" :alt="item.title"></div>
            <div class="related-title">{{ item.title }}</div>
          </div>
        </div>
      </div>

      <!-- 评论与点赞 -->
      <comment-section :news-id="newsId" />
    </div>

    <van-empty v-else-if="newsStore.error" :description="newsStore.error" image="error">
      <van-button size="small" type="primary" @click="loadDetail">重试</van-button>
    </van-empty>
    <van-empty v-else description="加载中..." />
  </div>
</template>

<script setup>
import { computed, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { showToast } from 'vant'
import { useNewsStore } from '../store/modules/news'
import { useHistoryStore } from '../store/modules/history'
import { useFavoriteStore } from '../store/modules/favorite'
import { useUserStore } from '../store/user'
import { formatDateTime } from '../utils/format'
import CommentSection from '../components/CommentSection.vue'

const route = useRoute()
const router = useRouter()
const newsStore = useNewsStore()
const historyStore = useHistoryStore()
const favoriteStore = useFavoriteStore()
const userStore = useUserStore()

const newsId = computed(() => Number(route.params.id))
const contentParagraphs = computed(() => {
  const content = newsStore.newsDetail?.content || ''
  return content.split('\n\n').filter(p => p.trim())
})
const isFavorite = computed(() => favoriteStore.isFavorite(newsId.value))

const onClickLeft = () => router.back()
const goToRelatedNews = id => router.push(`/news/detail/${id}`)

async function loadDetail() {
  const result = await newsStore.getNewsDetail(newsId.value)
  if (!result.success) return
  const detail = result.data
  // 本地历史同步（未登录时也能记录），服务端已由详情接口去重记录
  historyStore.addHistory(detail)
  favoriteStore.loadFavorites()
  if (userStore.getLoginStatus) {
    const status = await favoriteStore.checkFavoriteStatusApi(detail.id)
    if (status.success && !status.isLocal) {
      if (status.isFavorite && !favoriteStore.isFavorite(detail.id)) favoriteStore.addFavorite(detail)
      else if (!status.isFavorite && favoriteStore.isFavorite(detail.id)) favoriteStore.removeFavorite(detail.id)
    }
  }
}

async function toggleFavorite() {
  if (!userStore.getLoginStatus) {
    showToast('请先登录后再收藏')
    router.push('/login')
    return
  }
  const status = await favoriteStore.toggleFavorite(newsStore.newsDetail)
  if (status === true) showToast('已添加到收藏')
  else if (status === false) showToast('已取消收藏')
  else showToast('操作失败，请稍后重试')
}

onMounted(loadDetail)
watch(newsId, loadDetail)
</script>

<style scoped>
.news-detail {
  padding-top: 46px;
  padding-bottom: 50px;
  background-color: var(--background-color, #fff);
  min-height: 100vh;
}
.detail-content { padding: 16px; }
.title-container { display: flex; align-items: flex-start; justify-content: space-between; margin-bottom: 12px; }
.title { font-size: 22px; font-weight: bold; line-height: 1.4; margin: 0; flex: 1; }
.favorite-btn { flex-shrink: 0; margin-left: 10px; padding: 0; width: 36px; height: 36px; border-radius: 50%; }
.favorite-btn.is-favorite { color: #ff9500; }
.info { display: flex; flex-wrap: wrap; font-size: 12px; color: #999; margin-bottom: 16px; }
.info span { margin-right: 12px; }
.cover { margin-bottom: 16px; }
.cover img { width: 100%; border-radius: 4px; }
.content { font-size: 16px; line-height: 1.8; color: var(--text-color, #333); }
.content p { margin-bottom: 16px; text-align: justify; }
.related-news { margin-top: 24px; padding-top: 16px; border-top: 8px solid #f5f5f5; }
.related-news h3 { font-size: 18px; margin: 0 0 16px; }
.related-list { display: flex; flex-direction: column; gap: 12px; }
.related-item { display: flex; align-items: center; cursor: pointer; }
.related-image { width: 80px; height: 60px; margin-right: 12px; flex-shrink: 0; }
.related-image img { width: 100%; height: 100%; object-fit: cover; border-radius: 4px; }
.related-title { font-size: 14px; line-height: 1.4; flex: 1; }
</style>

