import { defineStore } from 'pinia'
import { getMe } from '@/api/auth'

export const useUserStore = defineStore('user', {
  state: () => ({
    id: null,
    email: '',
    nickname: '',
    avatar: null,
    role: '',
    inited: false,
  }),
  getters: {
    isAdmin: (s) => s.role === 'admin',
    isAuthenticated: (s) => !!s.id,
  },
  actions: {
    async fetchUser() {
      try {
        const res = await getMe()
        if (res && res.data) {
          this.id = res.data.id
          this.email = res.data.email
          this.nickname = res.data.nickname || ''
          this.avatar = res.data.avatar
          this.role = res.data.role || ''
        }
        this.inited = true
        return res
      } catch {
        this.inited = true
        return null
      }
    },
    setUser(payload) {
      if (payload) {
        this.id = payload.id
        this.email = payload.email || ''
        this.nickname = payload.nickname || ''
        this.avatar = payload.avatar
        this.role = payload.role || ''
      }
    },
    clearUser() {
      this.id = null
      this.email = ''
      this.nickname = ''
      this.avatar = null
      this.role = ''
    },
  },
})
