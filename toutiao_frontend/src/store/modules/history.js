import { defineStore } from 'pinia'
import http from '../../utils/http'
import { useUserStore } from '../user'

export const useHistoryStore = defineStore('history', {
  state: () => ({
    history: [],
    page: 1,
    hasMore: true,
    total: 0,
    loading: false,
  }),

  getters: {
    getHistory: (state) => state.history,
  },

  actions: {
    async addHistoryApi(newsId) {
      const userStore = useUserStore()
      if (!userStore.getLoginStatus) return { success: false, message: '请先登录' }
      try {
        const res = await http.post('/history/add', { newsId })
        if (res.data?.code === 200) return { success: true, data: res.data.data }
        return { success: false, message: res.data?.message || '添加浏览历史失败' }
      } catch (error) {
        return { success: false, message: error.response?.data?.message || '添加浏览历史失败' }
      }
    },

    addHistory(news) {
      const idx = this.history.findIndex(item => item.id === news.id)
      if (idx !== -1) this.history.splice(idx, 1)
      this.history.unshift({ ...news, viewTime: new Date().toISOString() })
      if (this.history.length > 50) this.history.pop()
      this.saveHistory()
    },

    replaceLocalHistory(list, total = list.length, hasMore = false) {
      this.history = list
      this.total = total
      this.hasMore = Boolean(hasMore)
      this.saveHistory()
    },

    clearHistory() {
      this.history = []
      this.total = 0
      this.hasMore = false
      this.saveHistory()
    },

    async clearHistoryApi() {
      const userStore = useUserStore()
      if (!userStore.getLoginStatus) {
        this.clearHistory()
        return { success: true, isLocal: true }
      }
      try {
        const res = await http.delete('/history/clear')
        if (res.data?.code === 200) {
          this.clearHistory()
          return { success: true, data: res.data.data }
        }
        return { success: false, message: res.data?.message || '清空浏览历史失败' }
      } catch (error) {
        return { success: false, message: error.response?.data?.message || '清空浏览历史失败' }
      }
    },

    removeHistory(id) {
      this.history = this.history.filter(item => item.id !== id)
      this.saveHistory()
    },

    /** 删除单条历史：id 为历史记录主键 historyId；本地按 news.id 匹配 */
    async removeHistoryApi(historyId, newsId = null) {
      const userStore = useUserStore()
      if (!userStore.getLoginStatus) {
        this.removeHistory(newsId ?? historyId)
        return { success: true, isLocal: true }
      }
      try {
        const res = await http.delete(`/history/delete/${historyId}`)
        if (res.data?.code === 200) {
          this.history = this.history.filter(item => item.historyId !== historyId)
          if (newsId) this.removeHistory(newsId)
          else this.saveHistory()
          this.total = Math.max(0, this.total - 1)
          return { success: true }
        }
        return { success: false, message: res.data?.message || '删除浏览历史失败' }
      } catch (error) {
        return { success: false, message: error.response?.data?.message || '删除浏览历史失败' }
      }
    },

    saveHistory() {
      try {
        localStorage.setItem('news_history', JSON.stringify(this.history))
      } catch {
        // 忽略存储配额异常
      }
    },

    loadHistory() {
      try {
        const saved = localStorage.getItem('news_history')
        if (saved) this.history = JSON.parse(saved)
      } catch {
        this.history = []
      }
    },

    async getHistoryListApi(page = 1, pageSize = 10, append = false) {
      const userStore = useUserStore()
      if (!userStore.getLoginStatus) {
        this.loadHistory()
        return { success: false, message: '请先登录', isLocal: true }
      }
      this.loading = true
      try {
        const res = await http.get('/history/list', { params: { page, pageSize } })
        if (res.data?.code === 200) {
          const { list, total, hasMore } = res.data.data
          this.history = append ? [...this.history, ...list] : list
          this.page = page
          this.total = total
          this.hasMore = Boolean(hasMore)
          this.saveHistory()
          return { success: true, data: res.data.data }
        }
        return { success: false, message: res.data?.message || '获取浏览历史失败' }
      } catch (error) {
        this.loadHistory()
        return { success: false, message: error.response?.data?.message || '获取浏览历史失败', isLocal: true }
      } finally {
        this.loading = false
      }
    },

    async loadMoreHistory() {
      if (!this.hasMore || this.loading) return
      return this.getHistoryListApi(this.page + 1, 10, true)
    }
  }
})


