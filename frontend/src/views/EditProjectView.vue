<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import api from '@/api/axios'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()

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
const fetchLoading = ref(true)
const project = ref(null)

onMounted(async () => {
  try {
    const { data } = await api.get(`/projects/${route.params.id}`)
    const p = data.data
    if (p.owner?.id !== auth.user?.id) { router.push(`/projects/${route.params.id}`); return }
    project.value = p
    title.value = p.title
    description.value = p.description || ''
    techStack.value = [...(p.tech_stack || [])]
    repoUrl.value = p.repo_url || ''
    liveUrl.value = p.live_url || ''
    isPublic.value = p.is_public
    status.value = p.status
  } catch (e) {
    error.value = 'Project not found.'
  } finally {
    fetchLoading.value = false
  }
})

function addTech() {
  const t = techInput.value.trim()
  if (t && !techStack.value.includes(t)) techStack.value.push(t)
  techInput.value = ''
}
function removeTech(t) { techStack.value = techStack.value.filter(x => x !== t) }
function onTechKeydown(e) {
  if (e.key === 'Enter' || e.key === ',') { e.preventDefault(); addTech() }
}

async function submit() {
  if (loading.value) return
  error.value = ''
  if (!title.value.trim()) { error.value = 'Project title is required.'; return }
  loading.value = true
  try {
    await api.patch(`/projects/${route.params.id}`, {
      title: title.value.trim(),
      description: description.value.trim(),
      tech_stack: techStack.value,
      repo_url: repoUrl.value.trim() || '',
      live_url: liveUrl.value.trim() || '',
      is_public: isPublic.value,
      status: status.value,
    })
    router.push(`/projects/${route.params.id}`)
  } catch (e) {
    error.value = e.response?.data?.error || 'Failed to update project.'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="max-w-2xl mx-auto px-5 sm:px-8 py-12">
    <RouterLink :to="`/projects/${route.params.id}`" class="inline-flex items-center gap-2 mb-8 transition-opacity hover:opacity-60" style="font-family:var(--font-mono);font-size:0.65rem;letter-spacing:0.08em;text-transform:uppercase;color:var(--color-text-3)">
      <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><line x1="19" y1="12" x2="5" y2="12"/><polyline points="12 19 5 12 12 5"/></svg>
      Back to Project
    </RouterLink>

    <div v-if="fetchLoading" class="space-y-4">
      <div class="h-8 rounded w-1/3 animate-pulse" style="background:var(--color-surface-2)"></div>
      <div class="h-4 rounded w-full animate-pulse" style="background:var(--color-surface-2)"></div>
    </div>

    <template v-else-if="project">
      <h1 style="font-family:var(--font-display);font-size:2rem;font-weight:700;color:var(--color-text)" class="mb-1">Edit Project</h1>
      <p style="color:var(--color-text-2);font-size:0.875rem" class="mb-8">Update your project details.</p>

      <div v-if="error" class="mb-6 px-4 py-3 border-l-2" style="border-color:var(--color-red);background:rgba(204,90,74,0.06)">
        <span style="font-size:0.8125rem;color:var(--color-red)">{{ error }}</span>
      </div>

      <form @submit.prevent="submit" class="space-y-6">
        <div>
          <label class="label">Project Title <span style="color:var(--color-red)">*</span></label>
          <input v-model="title" class="input" placeholder="Project title" maxlength="140" />
        </div>
        <div>
          <label class="label">Description</label>
          <textarea v-model="description" rows="4" class="input" placeholder="What are you building?"></textarea>
        </div>
        <div>
          <label class="label">Tech Stack</label>
          <div class="flex gap-2">
            <input v-model="techInput" @keydown="onTechKeydown" class="input flex-1" placeholder="Type a tech, press Enter or comma…" />
            <button type="button" @click="addTech" class="btn-ghost px-4">Add</button>
          </div>
          <div v-if="techStack.length" class="flex flex-wrap gap-1.5 mt-2.5">
            <span v-for="t in techStack" :key="t" class="badge cursor-pointer transition-opacity hover:opacity-60" @click="removeTech(t)" title="Click to remove">
              {{ t }}
              <svg width="9" height="9" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>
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
            {{ loading ? 'Saving…' : 'Save Changes' }}
          </button>
          <RouterLink :to="`/projects/${route.params.id}`" class="btn-ghost py-2.5 px-7">Cancel</RouterLink>
        </div>
      </form>
    </template>

    <div v-else class="py-16 text-center">
      <p style="color:var(--color-red);font-size:0.875rem">{{ error || 'Project not found.' }}</p>
    </div>
  </div>
</template>
