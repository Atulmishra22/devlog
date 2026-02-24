<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import api from '@/api/axios'

const router = useRouter()
const title = ref('')
const description = ref('')
const techInput = ref('')
const techStack = ref([])
const repoUrl = ref('')
const liveUrl = ref('')
const isPublic = ref(true)
const status = ref('active')
const error = ref('')
const loading = ref(false)

function addTech() {
  const t = techInput.value.trim()
  if (t && !techStack.value.includes(t)) techStack.value.push(t)
  techInput.value = ''
}

function removeTech(t) {
  techStack.value = techStack.value.filter(x => x !== t)
}

function onTechKeydown(e) {
  if (e.key === 'Enter' || e.key === ',') {
    e.preventDefault()
    addTech()
  }
}

async function submit() {
  if (loading.value) return
  error.value = ''
  if (!title.value.trim()) { error.value = 'Project title is required.'; return }
  loading.value = true
  try {
    const { data } = await api.post('/projects/', {
      title: title.value.trim(),
      description: description.value.trim(),
      tech_stack: techStack.value,
      repo_url: repoUrl.value.trim() || undefined,
      live_url: liveUrl.value.trim() || undefined,
      is_public: isPublic.value,
      status: status.value,
    })
    router.push(`/projects/${data.data.id}`)
  } catch (e) {
    error.value = e.response?.data?.error || 'Failed to create project.'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="max-w-2xl mx-auto px-5 sm:px-8 py-12">
    <RouterLink to="/dashboard" class="inline-flex items-center gap-2 mb-8 transition-opacity hover:opacity-60" style="font-family:var(--font-mono);font-size:0.65rem;letter-spacing:0.08em;text-transform:uppercase;color:var(--color-text-3)">
      <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><line x1="19" y1="12" x2="5" y2="12"/><polyline points="12 19 5 12 12 5"/></svg>
      Dashboard
    </RouterLink>

    <h1 style="font-family:var(--font-display);font-size:2rem;font-weight:700;color:var(--color-text)" class="mb-1">New Project</h1>
    <p style="color:var(--color-text-2);font-size:0.875rem" class="mb-8">Start documenting a project you're working on.</p>

    <div v-if="error" class="mb-6 px-4 py-3 border-l-2" style="border-color:var(--color-red);background:rgba(204,90,74,0.06)">
      <span style="font-size:0.8125rem;color:var(--color-red)">{{ error }}</span>
    </div>

    <form @submit.prevent="submit" class="space-y-6">
      <div>
        <label class="label">Project Title <span style="color:var(--color-red)">*</span></label>
        <input v-model="title" class="input" placeholder="e.g. My Portfolio Redesign" maxlength="140" />
        <p style="font-family:var(--font-mono);font-size:0.6rem;color:var(--color-text-3)" class="mt-1 text-right">{{ title.length }}/140</p>
      </div>

      <div>
        <label class="label">Description</label>
        <textarea v-model="description" rows="4" class="input" placeholder="What are you building? Why does it exist?"></textarea>
      </div>

      <div>
        <label class="label">Tech Stack</label>
        <div class="flex gap-2">
          <input v-model="techInput" @keydown="onTechKeydown" class="input flex-1" placeholder="Type a tech, press Enter or comma…" />
          <button type="button" @click="addTech" class="btn-ghost px-4">Add</button>
        </div>
        <div v-if="techStack.length" class="flex flex-wrap gap-1.5 mt-2.5">
          <span
            v-for="t in techStack"
            :key="t"
            class="badge cursor-pointer transition-opacity hover:opacity-60"
            @click="removeTech(t)"
            title="Click to remove"
          >
            {{ t }}
            <svg width="9" height="9" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round">
              <line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>
            </svg>
          </span>
        </div>
      </div>

      <div class="grid sm:grid-cols-2 gap-4">
        <div>
          <label class="label">Repository URL</label>
          <input v-model="repoUrl" type="url" class="input" placeholder="https://github.com/…" />
        </div>
        <div>
          <label class="label">Live URL</label>
          <input v-model="liveUrl" type="url" class="input" placeholder="https://…" />
        </div>
      </div>

      <div class="grid sm:grid-cols-2 gap-4">
        <div>
          <label class="label">Status</label>
          <select v-model="status" class="input" style="background:var(--color-surface-2)">
            <option value="active">Active</option>
            <option value="completed">Completed</option>
            <option value="archived">Archived</option>
          </select>
        </div>
        <div>
          <label class="label">Visibility</label>
          <div class="flex gap-2 mt-1">
            <button type="button" @click="isPublic = true" class="flex-1 px-3 py-2 text-xs border transition-all flex items-center justify-center gap-2" style="border-radius:1px;font-family:var(--font-mono)" :style="isPublic ? 'border-color:var(--color-amber);color:var(--color-amber)' : 'border-color:var(--color-border);color:var(--color-text-3)'">
              <svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg>
              Public
            </button>
            <button type="button" @click="isPublic = false" class="flex-1 px-3 py-2 text-xs border transition-all flex items-center justify-center gap-2" style="border-radius:1px;font-family:var(--font-mono)" :style="!isPublic ? 'border-color:var(--color-amber);color:var(--color-amber)' : 'border-color:var(--color-border);color:var(--color-text-3)'">
              <svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><rect x="3" y="11" width="18" height="11" rx="2" ry="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg>
              Private
            </button>
          </div>
        </div>
      </div>

      <div class="flex gap-3 pt-2">
        <button type="submit" :disabled="loading" class="btn-primary py-2.5 px-7">
          <svg v-if="loading" class="animate-spin" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0z" stroke-opacity="0.3"/><path d="M21 12a9 9 0 0 0-9-9"/></svg>
          {{ loading ? 'Creating…' : 'Create Project' }}
        </button>
        <RouterLink to="/dashboard" class="btn-ghost py-2.5 px-7">Cancel</RouterLink>
      </div>
    </form>
  </div>
</template>
