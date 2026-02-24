<script setup>
import { ref } from 'vue'
import { RouterLink, useRouter } from 'vue-router'
import { onClickOutside } from '@vueuse/core'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const router = useRouter()
const menuOpen = ref(false)
const mobileOpen = ref(false)
const dropdownRef = ref(null)

onClickOutside(dropdownRef, () => { menuOpen.value = false })

function logout() {
  menuOpen.value = false
  mobileOpen.value = false
  auth.logout()
  router.push('/')
}
</script>

<template>
  <nav class="sticky top-0 z-50 border-b" style="border-color:var(--color-border);background:rgba(13,11,8,0.96);backdrop-filter:blur(12px)">
    <!-- top amber accent line -->
    <div class="h-px w-full" style="background:var(--color-amber);opacity:0.6"></div>
    <div class="max-w-5xl mx-auto px-5 sm:px-8">
      <div class="flex items-center justify-between h-14">

        <!-- Logotype -->
        <RouterLink to="/" class="group flex items-center gap-3">
          <span style="font-family:var(--font-mono);font-size:0.75rem;letter-spacing:0.12em;color:var(--color-amber);font-weight:700" class="uppercase">Dev</span>
          <div class="w-px h-4" style="background:var(--color-border)"></div>
          <span style="font-family:var(--font-display);font-style:italic;font-size:1.125rem;font-weight:700;color:var(--color-text)" class="group-hover:opacity-80 transition-opacity">Log</span>
        </RouterLink>

        <!-- Center nav (desktop) -->
        <div class="hidden md:flex items-center gap-6">
          <RouterLink
            to="/explore"
            style="font-family:var(--font-mono);font-size:0.7rem;letter-spacing:0.1em;text-transform:uppercase"
            class="nav-link"
            active-class="nav-link-active"
          >Explore</RouterLink>
          <RouterLink
            v-if="auth.isAuthenticated"
            to="/dashboard"
            style="font-family:var(--font-mono);font-size:0.7rem;letter-spacing:0.1em;text-transform:uppercase"
            class="nav-link"
            active-class="nav-link-active"
          >Dashboard</RouterLink>
        </div>

        <!-- Right side (desktop) -->
        <div class="hidden md:flex items-center gap-3">
          <template v-if="auth.isAuthenticated">
            <RouterLink to="/projects/create" class="btn-primary text-[0.7rem] py-1.5 px-4">
              <svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round">
                <line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/>
              </svg>
              New Project
            </RouterLink>

            <div class="relative" ref="dropdownRef">
              <button
                @click="menuOpen = !menuOpen"
                class="flex items-center gap-2.5 transition-opacity hover:opacity-70"
              >
                <div class="w-7 h-7 flex items-center justify-center text-[11px] font-bold" style="background:var(--color-amber);color:#0d0b08;font-family:var(--font-mono);border-radius:1px">
                  {{ (auth.user?.username || 'U')[0].toUpperCase() }}
                </div>
                <span style="font-family:var(--font-mono);font-size:0.7rem;color:var(--color-text-2);letter-spacing:0.05em">{{ auth.user?.username }}</span>
                <svg :class="menuOpen ? 'rotate-180' : ''" class="transition-transform" width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round">
                  <polyline points="6 9 12 15 18 9"/>
                </svg>
              </button>

              <Transition name="slide-up">
                <div v-if="menuOpen" class="absolute right-0 mt-2 w-52 shadow-2xl overflow-hidden z-50" style="background:var(--color-surface);border:1px solid var(--color-border);border-radius:2px">
                  <div class="px-4 py-3 border-b" style="border-color:var(--color-border)">
                    <p style="font-family:var(--font-mono);font-size:0.6rem;letter-spacing:0.1em;color:var(--color-text-3);text-transform:uppercase">Signed in as</p>
                    <p style="font-size:0.8125rem;color:var(--color-text);font-weight:500" class="truncate mt-0.5">{{ auth.user?.email }}</p>
                  </div>
                  <RouterLink to="/dashboard" @click="menuOpen = false" class="dropdown-item flex items-center gap-2.5 px-4 py-2.5 transition-colors" style="font-size:0.8125rem;color:var(--color-text-2)">
                    <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><rect x="3" y="3" width="7" height="7"/><rect x="14" y="3" width="7" height="7"/><rect x="14" y="14" width="7" height="7"/><rect x="3" y="14" width="7" height="7"/></svg>
                    Dashboard
                  </RouterLink>
                  <RouterLink v-if="auth.isAdmin" to="/admin" @click="menuOpen = false" class="dropdown-item flex items-center gap-2.5 px-4 py-2.5 transition-colors" style="font-size:0.8125rem;color:var(--color-amber)">
                    <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>
                    Admin Panel
                  </RouterLink>
                  <RouterLink v-else-if="auth.isModerator" to="/moderation" @click="menuOpen = false" class="dropdown-item flex items-center gap-2.5 px-4 py-2.5 transition-colors" style="font-size:0.8125rem;color:var(--color-blue)">
                    <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>
                    Mod Panel
                  </RouterLink>
                  <button @click="logout" class="dropdown-item w-full flex items-center gap-2.5 px-4 py-2.5 transition-colors" style="font-size:0.8125rem;color:var(--color-red)">
                    <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><polyline points="16 17 21 12 16 7"/><line x1="21" y1="12" x2="9" y2="12"/></svg>
                    Sign Out
                  </button>
                </div>
              </Transition>
            </div>
          </template>

          <template v-else>
            <RouterLink to="/login" class="btn-ghost text-[0.7rem] py-1.5 px-4">Sign In</RouterLink>
            <RouterLink to="/register" class="btn-primary text-[0.7rem] py-1.5 px-4">Start Logging</RouterLink>
          </template>
        </div>

        <!-- Mobile hamburger -->
        <button @click="mobileOpen = !mobileOpen" class="md:hidden p-2 transition-opacity hover:opacity-70" style="color:var(--color-text-2)">
          <svg v-if="!mobileOpen" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">
            <line x1="3" y1="6" x2="21" y2="6"/><line x1="3" y1="12" x2="21" y2="12"/><line x1="3" y1="18" x2="21" y2="18"/>
          </svg>
          <svg v-else width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">
            <line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>
          </svg>
        </button>
      </div>
    </div>

    <!-- Mobile menu -->
    <Transition name="slide-up">
      <div v-if="mobileOpen" class="md:hidden border-t px-5 py-4 space-y-1" style="border-color:var(--color-border);background:var(--color-surface)">
        <RouterLink to="/explore" @click="mobileOpen = false" class="block px-3 py-2 transition-colors" style="font-family:var(--font-mono);font-size:0.7rem;letter-spacing:0.1em;text-transform:uppercase;color:var(--color-text-2)">Explore</RouterLink>
        <template v-if="auth.isAuthenticated">
          <RouterLink to="/dashboard" @click="mobileOpen = false" class="block px-3 py-2" style="font-family:var(--font-mono);font-size:0.7rem;letter-spacing:0.1em;text-transform:uppercase;color:var(--color-text-2)">Dashboard</RouterLink>
          <RouterLink v-if="auth.isAdmin" to="/admin" @click="mobileOpen = false" class="block px-3 py-2" style="font-family:var(--font-mono);font-size:0.7rem;letter-spacing:0.1em;text-transform:uppercase;color:var(--color-amber)">Admin Panel</RouterLink>
          <RouterLink v-else-if="auth.isModerator" to="/moderation" @click="mobileOpen = false" class="block px-3 py-2" style="font-family:var(--font-mono);font-size:0.7rem;letter-spacing:0.1em;text-transform:uppercase;color:var(--color-blue)">Mod Panel</RouterLink>
          <RouterLink to="/projects/create" @click="mobileOpen = false" class="block px-3 py-2" style="font-family:var(--font-mono);font-size:0.7rem;letter-spacing:0.1em;text-transform:uppercase;color:var(--color-amber)">+ New Project</RouterLink>
          <button @click="logout" class="block w-full text-left px-3 py-2" style="font-family:var(--font-mono);font-size:0.7rem;letter-spacing:0.1em;text-transform:uppercase;color:var(--color-red)">Sign Out</button>
        </template>
        <template v-else>
          <RouterLink to="/login" @click="mobileOpen = false" class="block px-3 py-2" style="font-family:var(--font-mono);font-size:0.7rem;letter-spacing:0.1em;text-transform:uppercase;color:var(--color-text-2)">Sign In</RouterLink>
          <RouterLink to="/register" @click="mobileOpen = false" class="block px-3 py-2" style="font-family:var(--font-mono);font-size:0.7rem;letter-spacing:0.1em;text-transform:uppercase;color:var(--color-amber)">Start Logging</RouterLink>
        </template>
      </div>
    </Transition>
  </nav>
</template>

<style scoped>
.nav-link { color: var(--color-text-2); transition: color 0.15s ease; }
.nav-link:hover { color: var(--color-text); }
.nav-link-active { color: var(--color-amber) !important; }
.dropdown-item:hover { background: var(--color-surface-2); }
</style>
