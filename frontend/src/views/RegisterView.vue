<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const router = useRouter()

const username = ref('')
const email = ref('')
const password = ref('')
const confirmPassword = ref('')
const error = ref('')
const loading = ref(false)
const showPass = ref(false)

const rules = [
  { label: 'At least 8 characters', test: (p) => p.length >= 8 },
  { label: 'Contains a number', test: (p) => /\d/.test(p) },
]

async function submit() {
  if (loading.value) return
  error.value = ''
  if (!username.value || !email.value || !password.value) { error.value = 'Please fill in all fields.'; return }
  if (password.value !== confirmPassword.value) { error.value = "Passwords don't match."; return }
  if (password.value.length < 8) { error.value = 'Password must be at least 8 characters.'; return }
  loading.value = true
  try {
    await auth.register(username.value, email.value, password.value)
    router.push('/dashboard')
  } catch (e) {
    error.value = e.response?.data?.error || 'Registration failed. Please try again.'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="min-h-[80vh] flex items-center justify-center px-5 py-16">
    <div class="w-full max-w-sm">
      <div class="mb-10">
        <div class="flex items-center gap-2 mb-6">
          <div class="w-px h-5" style="background:var(--color-amber)"></div>
          <span style="font-family:var(--font-mono);font-size:0.65rem;letter-spacing:0.15em;color:var(--color-text-3);text-transform:uppercase">DevLog</span>
        </div>
        <h1 style="font-family:var(--font-display);font-size:2rem;font-weight:700;color:var(--color-text);line-height:1.1">
          Start your<br><span style="font-style:italic;color:var(--color-amber)">logbook.</span>
        </h1>
        <p class="mt-3" style="color:var(--color-text-2);font-size:0.875rem">
          Already have an account?
          <RouterLink to="/login" style="color:var(--color-amber)" class="underline underline-offset-2">Sign in</RouterLink>
        </p>
      </div>

      <div v-if="error" class="mb-5 px-4 py-3 border-l-2 flex items-center gap-2" style="border-color:var(--color-red);background:rgba(192,82,69,0.08)">
        <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" style="color:var(--color-red)">
          <circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/>
        </svg>
        <span style="font-size:0.8125rem;color:var(--color-red)">{{ error }}</span>
      </div>

      <form @submit.prevent="submit" class="space-y-5">
        <div>
          <label class="label">Username</label>
          <input v-model="username" type="text" autocomplete="username" class="input" placeholder="your_handle" />
        </div>
        <div>
          <label class="label">Email</label>
          <input v-model="email" type="email" autocomplete="email" class="input" placeholder="you@example.com" />
        </div>
        <div>
          <label class="label">Password</label>
          <div class="relative">
            <input
              v-model="password"
              :type="showPass ? 'text' : 'password'"
              autocomplete="new-password"
              class="input pr-10"
              placeholder="Min. 8 characters"
            />
            <button type="button" @click="showPass = !showPass" class="absolute right-3 top-1/2 -translate-y-1/2 transition-opacity hover:opacity-60" style="color:var(--color-text-3)">
              <svg v-if="!showPass" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">
                <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/>
              </svg>
              <svg v-else width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">
                <path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94"/>
                <path d="M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19"/>
                <line x1="1" y1="1" x2="23" y2="23"/>
              </svg>
            </button>
          </div>
          <div class="flex gap-4 mt-2">
            <div v-for="rule in rules" :key="rule.label" class="flex items-center gap-1.5">
              <svg width="10" height="10" viewBox="0 0 24 24" fill="none" :stroke="rule.test(password) ? 'var(--color-green)' : 'var(--color-text-3)'" stroke-width="3" stroke-linecap="round">
                <polyline points="20 6 9 17 4 12"/>
              </svg>
              <span :style="rule.test(password) ? 'color:var(--color-green)' : 'color:var(--color-text-3)'" style="font-family:var(--font-mono);font-size:0.6rem;letter-spacing:0.04em">{{ rule.label }}</span>
            </div>
          </div>
        </div>
        <div>
          <label class="label">Confirm Password</label>
          <input v-model="confirmPassword" type="password" autocomplete="new-password" class="input" placeholder="••••••••" />
        </div>
        <button type="submit" :disabled="loading" class="btn-primary w-full justify-center py-3">
          <svg v-if="loading" class="animate-spin" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0z" stroke-opacity="0.3"/><path d="M21 12a9 9 0 0 0-9-9"/>
          </svg>
          {{ loading ? 'Creating account…' : 'Create Account' }}
        </button>
      </form>
    </div>
  </div>
</template>
