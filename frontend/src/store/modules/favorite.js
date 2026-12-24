import { defineStore } from 'pinia'
import http from '../../utils/http'
import { useUserStore } from '../user'

export const useFavoriteStore = defineStore('favorite', {
  state: () => ({
    favorites: [],
    page: 1,
    hasMore: true,
    total: 0,
    loading: false,
    error: ''
  }),

  getters: {
    getFavorites: (state) => state.favorites,
    isFavorite: (state) => (id) => state.favorites.some(item => item.id === id),
  },

  actions: {
    async checkFavoriteStatusApi(newsId) {
      const userStore = useUserStore()
      if (!userStore.getLoginStatus) {
        return { success: true, isFavorite: this.isFavorite(newsId), isLocal: true }
      }
      try {
        const res = await http.get('/favorite/check', { params: { newsId } })
        if (res.data?.code === 200) {
          return { success: true, isFavorite: res.data.data.isFavorite }
        }
        return { success: false, message: res.data?.message || '获取收藏状态失败' }
      } catch (error) {
        return { success: false, message: error.response?.data?.message || '获取收藏状态失败' }
      }
    },

    async addFavoriteApi(newsId) {
      const userStore = useUserStore()
      if (!userStore.getLoginStatus) return { success: false, message: '请先登录' }
      try {
        const res = await http.post('/favorite/add', { newsId })
        if (res.data?.code === 200) return { success: true, data: res.data.data }
        return { success: false, message: res.data?.message || '收藏失败' }
      } catch (error) {
        return { success: false, message: error.response?.data?.message || '收藏失败' }
      }
    },

    async removeFavoriteApi(newsId) {
      const userStore = useUserStore()
      if (!userStore.getLoginStatus) return { success: false, message: '请先登录' }
      try {
        const res = await http.delete('/favorite/remove', { params: { newsId } })
        if (res.data?.code === 200) return { success: true }
        return { success: false, message: res.data?.message || '取消收藏失败' }
      } catch (error) {
        return { success: false, message: error.response?.data?.message || '取消收藏失败' }
      }
    },

    addFavorite(news) {
      if (!this.isFavorite(news.id)) {
        this.favorites.unshift({ ...news, favoriteTime: new Date().toISOString() })
        this.saveFavorites()
      }
    },

    removeFavorite(id) {
      this.favorites = this.favorites.filter(item => item.id !== id)
      this.saveFavorites()
    },

    async toggleFavorite(news) {
      if (!news || !news.id) return null
      const result = this.isFavorite(news.id)
        ? await this.removeFavoriteApi(news.id)
        : await this.addFavoriteApi(news.id)
      if (!result.success) return null
      if (this.isFavorite(news.id)) {
        this.removeFavorite(news.id)
        return false
      }
      this.addFavorite(news)
      return true
    },

    clearFavorites() {
      this.favorites = []
      this.total = 0
      this.hasMore = false
      this.saveFavorites()
    },

    async clearFavoritesApi() {
      const userStore = useUserStore()
      if (!userStore.getLoginStatus) return { success: false, message: '请先登录' }
      try {
        const res = await http.delete('/favorite/clear')
        if (res.data?.code === 200) {
          this.clearFavorites()
          return { success: true, data: res.data.data }
        }
        return { success: false, message: res.data?.message || '清空收藏失败' }
      } catch (error) {
        return { success: false, message: error.response?.data?.message || '清空收藏失败' }
      }
    },

    saveFavorites() {
      try {
        localStorage.setItem('news_favorites', JSON.stringify(this.favorites))
      } catch {
        // 忽略存储配额异常
      }
    },

    loadFavorites() {
      try {
        const saved = localStorage.getItem('news_favorites')
        if (saved) this.favorites = JSON.parse(saved)
      } catch {
        this.favorites = []
      }
    },

    async getFavoriteListApi(page = 1, pageSize = 10, append = false) {
      const userStore = useUserStore()
      if (!userStore.getLoginStatus) {
        this.loadFavorites()
        return { success: false, message: '请先登录', isLocal: true }
      }
      this.loading = true
      this.error = ''
      try {
        const res = await http.get('/favorite/list', { params: { page, pageSize } })
        if (res.data?.code === 200) {
          const { list, total, hasMore } = res.data.data
          this.favorites = append ? [...this.favorites, ...list] : list
          this.page = page
          this.total = total
          this.hasMore = Boolean(hasMore)
          this.saveFavorites()
          return { success: true, data: res.data.data }
        }
        return { success: false, message: res.data?.message || '获取收藏列表失败' }
      } catch (error) {
        this.loadFavorites()
        return { success: false, message: error.response?.data?.message || '获取收藏列表失败', isLocal: true }
      } finally {
        this.loading = false
      }
    },

    async loadMoreFavorites() {
      if (!this.hasMore || this.loading) return
      return this.getFavoriteListApi(this.page + 1, 10, true)
    }
  }
})


