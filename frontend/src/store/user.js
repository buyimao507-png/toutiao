import { defineStore } from 'pinia'
import http from '../utils/http'

export const useUserStore = defineStore('user', {
  state: () => ({
    userInfo: null,
    token: '',
    isLogin: false,
    userBio: '这是我的个人简介'
  }),

  getters: {
    getUserInfo: (state) => state.userInfo,
    getToken: (state) => state.token,
    getLoginStatus: (state) => state.isLogin,
    getUserBio: (state) => state.userInfo?.bio || state.userBio
  },

  actions: {
    _applyAuth(data) {
      this.userInfo = data.userInfo
      this.token = data.token
      this.isLogin = true
    },

    async login(userData) {
      try {
        const res = await http.post('/user/login', {
          username: userData.username,
          password: userData.password
        })
        if (res.data?.code === 200) {
          this._applyAuth(res.data.data)
          return { success: true, message: '登录成功' }
        }
        return { success: false, message: res.data?.message || '登录失败' }
      } catch (error) {
        return { success: false, message: error.response?.data?.message || '登录请求失败' }
      }
    },

    async register(userData) {
      try {
        const res = await http.post('/user/register', {
          username: userData.username,
          password: userData.password
        })
        if (res.data?.code === 200) {
          this._applyAuth(res.data.data)
          return { success: true, message: '注册成功' }
        }
        return { success: false, message: res.data?.message || '注册失败' }
      } catch (error) {
        return { success: false, message: error.response?.data?.message || '注册请求失败' }
      }
    },

    async logout() {
      try {
        if (this.token) await http.post('/user/logout')
      } catch {
        // 服务端登出失败也清理本地状态
      }
      this.userInfo = null
      this.token = ''
      this.isLogin = false
    },

    async getUserInfoDetail() {
      if (!this.token) return { success: false, message: '未登录' }
      try {
        const res = await http.get('/user/info')
        if (res.data?.code === 200) {
          this.userInfo = res.data.data
          return { success: true, message: '获取用户信息成功', data: res.data.data }
        }
        return { success: false, message: res.data?.message || '获取用户信息失败' }
      } catch (error) {
        return { success: false, message: error.response?.data?.message || '获取用户信息失败' }
      }
    },

    async updateUserProfile(payload) {
      if (!this.token) return { success: false, message: '未登录' }
      try {
        const res = await http.put('/user/update', payload)
        if (res.data?.code === 200) {
          this.userInfo = res.data.data
          return { success: true, message: '更新用户信息成功', data: res.data.data }
        }
        return { success: false, message: res.data?.message || '更新失败' }
      } catch (error) {
        return { success: false, message: error.response?.data?.message || '更新失败' }
      }
    },

    async updateUserBio(bio) {
      return this.updateUserProfile({ bio })
    },

    async updatePassword(oldPassword, newPassword) {
      if (!this.token) return { success: false, message: '未登录' }
      try {
        const res = await http.put('/user/password', { oldPassword, newPassword })
        if (res.data?.code === 200) {
          return { success: true, message: '密码修改成功' }
        }
        return { success: false, message: res.data?.message || '密码修改失败' }
      } catch (error) {
        return { success: false, message: error.response?.data?.message || '密码修改失败' }
      }
    }
  },

  persist: {
    key: 'user-store',
    storage: localStorage,
  }
})
