import { defineStore } from 'pinia'
import { ref, watch } from 'vue'

export const useThemeStore = defineStore('theme', () => {
  // Default to dark; only go light if user explicitly chose it before
  const isDark = ref(localStorage.getItem('devlog_theme') !== 'light')

  function toggle() {
    isDark.value = !isDark.value
  }

  // Apply class to <html> and persist immediately on every change
  watch(
    isDark,
    (dark) => {
      localStorage.setItem('devlog_theme', dark ? 'dark' : 'light')
      document.documentElement.classList.toggle('light', !dark)
    },
    { immediate: true },
  )

  return { isDark, toggle }
})
