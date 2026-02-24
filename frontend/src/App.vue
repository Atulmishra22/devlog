<script setup>
import { RouterView } from 'vue-router'
import Navbar from '@/components/Navbar.vue'
import { useAuthStore } from '@/stores/auth'
import { useThemeStore } from '@/stores/theme'

const auth = useAuthStore()
auth.initFromStorage()

// Initialize theme — applies html.light class from localStorage immediately
useThemeStore()
</script>

<template>
  <div class="min-h-screen flex flex-col" style="background-color:var(--color-bg)">
    <Navbar />
    <main class="flex-1">
      <RouterView v-slot="{ Component }">
        <Transition name="page-fade" mode="out-in">
          <component :is="Component" />
        </Transition>
      </RouterView>
    </main>
    <footer class="border-t border-[var(--color-border)] mt-auto">
      <div class="max-w-5xl mx-auto px-6 py-5 flex items-center justify-between">
        <span style="font-family:var(--font-mono)" class="text-[11px] text-[var(--color-text-3)] tracking-widest uppercase">DevLog &copy; 2026</span>
        <span style="font-family:var(--font-mono)" class="text-[11px] text-[var(--color-text-3)]">Build in public.</span>
      </div>
    </footer>
  </div>
</template>
