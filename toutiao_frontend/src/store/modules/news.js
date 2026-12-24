import { defineStore } from 'pinia'
import http from '../../utils/http'

export const useNewsStore = defineStore('news', {
  state: () => ({
    newsList: [],
    newsDetail: null,
    categories: [],
    currentCategory: 1,
    loading: false,
    refreshing: false,
    finished: false,
    hasMore: true,
    error: '',
    categoriesLoading: false
  }),

  actions: {
    async getCategories() {
      if (this.categoriesLoading) return
      this.categoriesLoading = true
      try {
        const res = await http.get('/news/categories')
        if (res.data?.code === 200) {
          this.categories = [...res.data.data, { id: 'more', name: '更多' }]
          if (!this.currentCategory && this.categories.length > 0) {
            this.currentCategory = this.categories[0].id
          }
          if (!this.newsList.length) {
            await this.getNewsList(true)
          }
        }
      } catch (error) {
        this.error = error.response?.data?.message || '获取分类失败'
      } finally {
        this.categoriesLoading = false
      }
    },

    changeCategory(categoryId) {
      if (this.currentCategory === categoryId) return
      this.currentCategory = categoryId
      this.newsList = []
      this.finished = false
      this.hasMore = true
      this.getNewsList(true)
    },

    async getNewsList(isRefresh = false) {
      if (isRefresh) {
        this.refreshing = true
        this.newsList = []
        this.finished = false
        this.hasMore = true
      }
      if (this.loading || (!isRefresh && this.finished)) return
      this.loading = true
      this.error = ''
      try {
        const page = isRefresh ? 1 : Math.floor(this.newsList.length / 10) + 1
        const res = await http.get('/news/list', {
          params: { categoryId: this.currentCategory, page, pageSize: 10 }
        })
        if (res.data?.code === 200) {
          const { list, hasMore } = res.data.data
          this.newsList = isRefresh ? list : [...this.newsList, ...list]
          this.hasMore = Boolean(hasMore)
          this.finished = !hasMore || list.length < 10
        }
      } catch (error) {
        this.error = error.response?.data?.message || '加载新闻失败，请稍后重试'
        this.finished = true
      } finally {
        this.loading = false
        this.refreshing = false
      }
    },

    async getNewsDetail(id) {
      this.newsDetail = null
      this.error = ''
      try {
        const res = await http.get('/news/detail', { params: { id } })
        if (res.data?.code === 200) {
          this.newsDetail = res.data.data
          return { success: true, data: res.data.data }
        }
        this.error = res.data?.message || '加载新闻失败'
        return { success: false, message: this.error }
      } catch (error) {
        this.error = error.response?.data?.message || '加载新闻失败'
        return { success: false, message: this.error }
      }
    },

    getCategoryName(categoryId) {
      const category = this.categories.find(item => item.id === categoryId)
      return category ? category.name : '未知'
    }
  }
})


