<template>
  <div class="home">
    <van-nav-bar :title="$t('home.title')" fixed />

    <!-- 顶部搜索入口 -->
    <div class="search-bar" @click="router.push('/search')">
      <van-icon name="search" />
      <span>{{ $t('common.search') }}</span>
    </div>

    <div class="more-options">
      <div class="more-tab" @click="goToCategory">
        {{ $t('home.more') }} <van-icon name="arrow" />
      </div>
    </div>

    <div class="category-tabs">
      <van-tabs v-model:active="activeTab" sticky swipeable animated @change="onTabChange">
        <van-tab
          v-for="category in displayCategories"
          :key="category.id"
          :title="getCategoryTranslation(category.name)"
        >
          <van-pull-refresh v-model="newsStore.refreshing" @refresh="onRefresh">
            <van-empty
              v-if="newsStore.error && !newsStore.newsList.length"
              :description="newsStore.error"
              image="error"
            >
              <van-button size="small" type="primary" @click="onRefresh">重试</van-button>
            </van-empty>
            <van-list
              v-else
              v-model:loading="newsStore.loading"
              :finished="newsStore.finished"
              :finished-text="$t('home.noMore')"
              @load="onLoad"
            >
              <news-item v-for="item in newsStore.newsList" :key="item.id" :news="item" />
            </van-list>
          </van-pull-refresh>
        </van-tab>
      </van-tabs>
    </div>

    <tab-bar />
  </div>
</template>

<script setup>
import { ref, onMounted, watch, computed } from 'vue'
import { useNewsStore } from '../store/modules/news'
import { useRouter, useRoute } from 'vue-router'
import { useI18n } from 'vue-i18n'
import NewsItem from '../components/NewsItem.vue'
import TabBar from '../components/TabBar.vue'

const newsStore = useNewsStore()
const router = useRouter()
const route = useRoute()
const { t } = useI18n()
const activeTab = ref(0)

const CATEGORY_MAP = {
  '头条': 'headline', '社会': 'society', '国内': 'domestic', '国际': 'international',
  '娱乐': 'entertainment', '体育': 'sports', '军事': 'military', '科技': 'technology',
  '财经': 'finance', '更多': 'more'
}

const displayCategories = computed(() =>
  newsStore.categories.filter(category => category.id !== 'more' && category.name !== '更多')
)

const getCategoryTranslation = (name) => {
  const key = CATEGORY_MAP[name]
  return key ? t(`home.categories.${key}`) : name
}

const onTabChange = (index) => {
  const category = displayCategories.value[index]
  if (category) newsStore.changeCategory(category.id)
}

// 监听路由中的 categoryId（来自分类页跳转）
watch(
  () => route.query.categoryId,
  (newCategoryId) => {
    if (!newCategoryId || !displayCategories.value.length) return
    const id = Number(newCategoryId)
    const index = displayCategories.value.findIndex(c => c.id === id)
    if (index !== -1) {
      activeTab.value = index
      newsStore.changeCategory(id)
    }
  }
)

watch(
  displayCategories,
  (list) => {
    if (!list.length) return
    const requested = Number(route.query.categoryId)
    const index = requested
      ? list.findIndex(c => c.id === requested)
      : Math.max(0, list.findIndex(c => c.id === newsStore.currentCategory))
    activeTab.value = index >= 0 ? index : 0
    newsStore.changeCategory(list[activeTab.value].id)
  },
  { once: true }
)

onMounted(() => {
  newsStore.getCategories().then(() => {
    if (!newsStore.newsList.length) newsStore.getNewsList(true)
  })
})

const goToCategory = () => router.push('/category')
const onRefresh = () => newsStore.getNewsList(true)
const onLoad = () => newsStore.getNewsList()
</script>

<style scoped>
.home {
  padding-top: 46px;
  padding-bottom: 50px;
  background-color: #f7f8fa;
  min-height: 100vh;
}

.search-bar {
  margin: 10px 16px;
  padding: 9px 12px;
  background: #fff;
  border-radius: 18px;
  color: #969799;
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
}

.category-tabs {
  margin-bottom: 10px;
  position: relative;
}

.more-options {
  position: fixed;
  right: 0;
  top: 46px;
  background-color: #fff;
  padding: 0;
  border-radius: 4px 0 0 4px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  z-index: 1000;
  height: 44px;
  display: flex;
  align-items: center;
}

.more-tab {
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  color: #1989fa;
  font-weight: bold;
  height: 100%;
  padding: 0 10px;
}
</style>

