import { defineStore } from 'pinia'
import { login as loginApi, logout as logoutApi, getUserInfo } from '@/api/auth'
import { setToken, getToken, removeToken } from '@/utils/auth'

export const useUserStore = defineStore('user', {
  state: () => ({
    token: getToken(),
    userInfo: null
  }),

  getters: {
    isLoggedIn: (state) => !!state.token,
    username: (state) => state.userInfo?.username || '',
    realName: (state) => state.userInfo?.real_name || state.userInfo?.username || '',
    isAdmin: (state) => state.userInfo?.is_admin || false,
    isTeacher: (state) => state.userInfo?.is_teacher || false
  },

  actions: {
    /**
     * 登录
     * @param {Object} credentials - 登录凭证 { username, password }
     */
    async login(credentials) {
      try {
        const res = await loginApi(credentials)
        this.token = res.data.access
        setToken(res.data.access)
        localStorage.setItem('refresh_token', res.data.refresh)
        this.userInfo = res.data.user
        return res.data.user
      } catch (error) {
        throw error
      }
    },

    /**
     * 登出
     */
    async logout() {
      try {
        await logoutApi()
      } catch (error) {
        console.error('登出失败:', error)
      } finally {
        this.token = ''
        this.userInfo = null
        removeToken()
        localStorage.removeItem('refresh_token')
      }
    },

    /**
     * 获取用户信息
     */
    async getUserInfo() {
      try {
        const res = await getUserInfo()
        this.userInfo = res.data
        return res.data
      } catch (error) {
        throw error
      }
    },

    /**
     * 更新用户信息
     * @param {Object} info - 用户信息
     */
    updateUserInfo(info) {
      this.userInfo = { ...this.userInfo, ...info }
    }
  }
})
