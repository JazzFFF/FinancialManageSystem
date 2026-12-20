/**
 * 主题 Store：currentTheme、sidebarCollapsed、setTheme、applyTheme、toggleSidebar、initTheme。
 */
import { defineStore } from 'pinia'

const THEME_KEY = 'app-theme'
const SIDEBAR_KEY = 'app-sidebar-collapsed'

export const useThemeStore = defineStore('theme', {
  state: () => ({
    currentTheme: 'matrix',
    sidebarCollapsed: false,
    themes: [
      { name: 'matrix', label: '黑客帝国', icon: '', description: '默认深色绿调' },
      { name: 'fresh-mint', label: '清新薄荷', icon: '', description: '浅色绿调护眼' },
    ],
  }),
  actions: {
    initTheme() {
      const saved = localStorage.getItem(THEME_KEY)
      if (saved) this.currentTheme = saved
      const side = localStorage.getItem(SIDEBAR_KEY)
      if (side !== null) this.sidebarCollapsed = side === '1'
      this.applyTheme()
    },
    applyTheme() {
      document.body.classList.forEach((c) => {
        if (c.startsWith('theme-')) document.body.classList.remove(c)
      })
      document.body.classList.add(`theme-${this.currentTheme}`)
    },
    setTheme(name) {
      this.currentTheme = name
      localStorage.setItem(THEME_KEY, name)
      this.applyTheme()
    },
    toggleSidebar() {
      this.sidebarCollapsed = !this.sidebarCollapsed
      localStorage.setItem(SIDEBAR_KEY, this.sidebarCollapsed ? '1' : '0')
    },
  },
})
