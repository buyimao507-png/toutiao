<template>
  <div class="favorite-container">
    <van-nav-bar
      title="我的收藏"
      left-text="返回"
      left-arrow
      @click-left="router.back()"
      right-text="清空"
      @click-right="onClickClear"
      fixed
    />

    <van-list
      v-if="favoriteStore.getFavorites.length"
      v-model:loading="favoriteStore.loading"
      :finished="!favoriteStore.hasMore"
      finished-text="没有更多了"
      @load="onLoadMore"
    >
      <div class="favorite-item" v-for="item in favoriteStore.getFavorites" :key="item.favoriteId || item.id">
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
                  <span>收藏: {{ formatDateTime(item.favoriteTime) }}</span>
                </div>
              </div>
            </div>
          </template>
        </van-cell>
        <van-button class="delete-btn" type="danger" size="mini" icon="cross" @click="confirmDelete(item.id)" />
      </div>
    </van-list>

    <van-empty v-else-if="!favoriteStore.loading" description="暂无收藏内容" />
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { showDialog, showToast } from 'vant'
import { useFavoriteStore } from '../store/modules/favorite'
import { formatDateTime } from '../utils/format'

const router = useRouter()
const favoriteStore = useFavoriteStore()

async function confirmDelete(id) {
  try {
    await showDialog({ title: '提示', message: '确定要删除这条收藏吗？', showCancelButton: true })
    const result = await favoriteStore.removeFavoriteApi(id)
    if (result.success) {
      favoriteStore.removeFavorite(id)
      showToast('已取消收藏')
    } else {
      showToast(result.message || '删除失败')
    }
  } catch {
    // 取消删除
  }
}

async function onClickClear() {
  try {
    await showDialog({ title: '提示', message: '确定要清空所有收藏吗？', showCancelButton: true })
    const result = await favoriteStore.clearFavoritesApi()
    if (result.success) showToast('已清空收藏')
    else showToast(result.message || '清空失败')
  } catch {
    // 取消清空
  }
}

function onLoadMore() {
  if (favoriteStore.hasMore) favoriteStore.loadMoreFavorites()
}

onMounted(() => favoriteStore.getFavoriteListApi())
</script>

<style scoped>
.favorite-container {
  padding-top: 46px;
  padding-bottom: 50px;
  background-color: #f7f8fa;
  min-height: 100vh;
}
.favorite-list, .van-list { padding: 10px; }
.favorite-item { position: relative; margin-bottom: 10px; background-color: #fff; border-radius: 8px; overflow: hidden; }
.news-item { display: flex; padding: 10px 0; }
.news-image { width: 120px; height: 80px; margin-right: 12px; flex-shrink: 0; }
.news-image img { width: 100%; height: 100%; object-fit: cover; border-radius: 4px; }
.news-info { flex: 1; display: flex; flex-direction: column; justify-content: space-between; }
.news-title { font-size: 16px; font-weight: bold; line-height: 1.4; margin-bottom: 8px; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; text-overflow: ellipsis; }
.news-meta { font-size: 12px; color: #999; display: flex; flex-wrap: wrap; gap: 10px; }
.delete-btn { position: absolute; top: 50%; right: 10px; transform: translateY(-50%); z-index: 10; width: 24px; height: 24px; padding: 0; border-radius: 50%; }
</style>

