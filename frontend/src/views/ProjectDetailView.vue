<script setup>
import { ref, computed, watch } from 'vue'
import { useRoute, useRouter, RouterLink } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import api from '@/api/axios'
import LogEntry from '@/components/LogEntry.vue'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()
const project = ref(null)
const logs = ref([])
const loading = ref(true)
const logsLoading = ref(false)
const error = ref('')
const logPage = ref(1)
const logMeta = ref(null)
const confirmDelete = ref(false)
const deleting = ref(false)

const showLogForm = ref(false)
const newLogTitle = ref('')
const newLogContent = ref('')
const newLogMood = ref('')
const submittingLog = ref(false)

const isOwner = computed(() =>
  auth.isAuthenticated && project.value?.owner?.id === auth.user?.id
)

const moods = ['excited', 'productive', 'stuck', 'learning', 'happy']
const moodEmoji = { excited: '🚀', productive: '⚡', stuck: '🔧', learning: '📚', happy: '😊' }

// Handles both initial mount (immediate:true) and navigating between projects (component reuse)
watch(
  () => route.params.id,
  async (newId, oldId) => {
    if (!newId || newId === oldId) return
    project.value = null
    logs.value = []
    logPage.value = 1
    logMeta.value = null
    error.value = ''
    await fetchProject()
    await fetchLogs()
  },
  { immediate: true }
)

async function fetchProject() {
  loading.value = true
  error.value = ''
  try {
    const { data } = await api.get(`/projects/${route.params.id}`)
    project.value = data.data
  } catch (e) {
    error.value = e.response?.status === 404 ? 'Project not found.' : 'Failed to load project.'
  } finally {
    loading.value = false
  }
}

async function fetchLogs(reset = false) {
  if (reset) logPage.value = 1
  logsLoading.value = true
  try {
    const { data } = await api.get(`/logs/project/${route.params.id}?page=${logPage.value}`)
    if (reset || logPage.value === 1) {
      logs.value = data.data.items
    } else {
      logs.value.push(...data.data.items)
    }
    logMeta.value = data.data.meta
  } catch (e) {
    // silent
  } finally {
    logsLoading.value = false
  }
}

async function submitLog() {
  if (!newLogContent.value.trim() || submittingLog.value) return
  submittingLog.value = true
  try {
    const { data } = await api.post(`/logs/project/${route.params.id}`, {
      title: newLogTitle.value.trim(),
      content: newLogContent.value.trim(),
      mood: newLogMood.value || undefined,
    })
    logs.value.unshift(data.data)
    project.value.log_count++
    newLogTitle.value = ''
    newLogContent.value = ''
    newLogMood.value = ''
    showLogForm.value = false
  } catch (e) { console.error(e) } finally { submittingLog.value = false }
}

function onLogDeleted(id) {
  logs.value = logs.value.filter(l => l.id !== id)
  project.value.log_count--
}

function onLogUpdated(updated) {
  const idx = logs.value.findIndex(l => l.id === updated.id)
  if (idx !== -1) logs.value[idx] = updated
}

async function deleteProject() {
  if (deleting.value) return
  deleting.value = true
  try {
    await api.delete(`/projects/${project.value.id}`)
    router.push('/dashboard')
  } catch (e) { console.error(e); deleting.value = false }
}

async function toggleStar() {
  if (!auth.isAuthenticated) { router.push('/login'); return }
  try {
    const { data } = await api.post(`/projects/${project.value.id}/star`)
    project.value.is_starred = data.data.starred
    project.value.star_count = data.data.star_count
  } catch (e) { console.error(e) }
}

function formatDate(iso) {
  return new Date(iso).toLocaleDateString('en-US', { year: 'numeric', month: 'long', day: 'numeric' })
}

const statusLabel = { active: 'Active', completed: 'Done', archived: 'Archived' }
const statusStyle = {
  active:    'color:var(--color-green)',
  completed: 'color:var(--color-blue)',
  archived:  'color:var(--color-text-3)',
}
</script>

<template>
  <div class="max-w-5xl mx-auto px-5 sm:px-8 py-12">
    <!-- Loading -->
    <div v-if="loading" class="space-y-4">
      <div class="h-5 rounded w-24 animate-pulse mb-6" style="background:var(--color-surface-2)"></div>
      <div class="h-8 rounded w-1/2 animate-pulse mb-3" style="background:var(--color-surface-2)"></div>
      <div class="h-4 rounded w-full animate-pulse" style="background:var(--color-surface-2)"></div>
    </div>

    <!-- Error -->
    <div v-else-if="error" class="py-20 text-center">
      <p style="color:var(--color-red);font-size:0.875rem" class="mb-4">{{ error }}</p>
      <RouterLink to="/explore" class="btn-ghost text-sm">← Back to Explore</RouterLink>
    </div>

    <!-- Project -->
    <div v-else-if="project">
      <!-- Breadcrumb -->
      <div class="flex items-center gap-2 mb-8" style="font-family:var(--font-mono);font-size:0.65rem;letter-spacing:0.06em">
        <RouterLink to="/explore" class="transition-opacity hover:opacity-60" style="color:var(--color-text-3)">Explore</RouterLink>
        <span style="color:var(--color-border)">›</span>
        <span style="color:var(--color-text-2)">{{ project.title }}</span>
      </div>

      <!-- Project header -->
      <div class="mb-10">
        <div class="flex items-start justify-between gap-6">
          <div class="flex-1 min-w-0">
            <!-- Status + meta -->
            <div class="flex items-center gap-3 mb-3">
              <span style="font-family:var(--font-mono);font-size:0.6rem;letter-spacing:0.1em;text-transform:uppercase;font-weight:600" :style="statusStyle[project.status]">{{ statusLabel[project.status] }}</span>
              <span style="color:var(--color-border)">·</span>
              <span style="font-family:var(--font-mono);font-size:0.6rem;color:var(--color-text-3)">{{ project.owner?.username }}</span>
              <span style="color:var(--color-border)">·</span>
              <span style="font-family:var(--font-mono);font-size:0.6rem;color:var(--color-text-3)">{{ formatDate(project.created_at) }}</span>
            </div>

            <h1 style="font-family:var(--font-display);font-size:clamp(1.5rem,3vw,2.25rem);font-weight:700;color:var(--color-text);line-height:1.15" class="mb-3">{{ project.title }}</h1>
            <p v-if="project.description" style="font-size:0.9375rem;line-height:1.75;color:var(--color-text-2);max-width:65ch" class="mb-4">{{ project.description }}</p>

            <!-- Tech stack -->
            <div v-if="project.tech_stack?.length" class="flex flex-wrap gap-1.5 mb-4">
              <span v-for="tech in project.tech_stack" :key="tech" class="badge">{{ tech }}</span>
            </div>

            <!-- Links -->
            <div class="flex items-center gap-3 flex-wrap">
              <a v-if="project.repo_url" :href="project.repo_url" target="_blank" rel="noopener" class="btn-ghost text-xs py-1.5 px-4">
                <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M9 19c-5 1.5-5-2.5-7-3m14 6v-3.87a3.37 3.37 0 0 0-.94-2.61c3.14-.35 6.44-1.54 6.44-7A5.44 5.44 0 0 0 20 4.77 5.07 5.07 0 0 0 19.91 1S18.73.65 16 2.48a13.38 13.38 0 0 0-7 0C6.27.65 5.09 1 5.09 1A5.07 5.07 0 0 0 5 4.77a5.44 5.44 0 0 0-1.5 3.78c0 5.42 3.3 6.61 6.44 7A3.37 3.37 0 0 0 9 18.13V22"/></svg>
                Repo
              </a>
              <a v-if="project.live_url" :href="project.live_url" target="_blank" rel="noopener" class="btn-ghost text-xs py-1.5 px-4">
                <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg>
                Live
              </a>
            </div>
          </div>

          <!-- Right: star + owner actions -->
          <div class="flex flex-col items-end gap-3 flex-shrink-0">
            <button
              @click="toggleStar"
              class="flex items-center gap-2 transition-opacity hover:opacity-70"
              :style="project.is_starred ? 'color:var(--color-amber)' : 'color:var(--color-text-3)'"
            >
              <svg width="15" height="15" viewBox="0 0 24 24" :fill="project.is_starred ? 'currentColor' : 'none'" stroke="currentColor" stroke-width="2" stroke-linecap="round">
                <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>
              </svg>
              <span style="font-family:var(--font-mono);font-size:0.7rem">{{ project.star_count }}</span>
            </button>

            <template v-if="isOwner">
              <RouterLink :to="`/projects/${project.id}/edit`" class="btn-ghost text-xs py-1.5 px-4">Edit</RouterLink>
              <button @click="confirmDelete = !confirmDelete" class="btn-danger text-xs py-1.5 px-4">Delete</button>
            </template>
          </div>
        </div>

        <!-- Delete confirm -->
        <div v-if="confirmDelete" class="mt-6 px-4 py-3 border-l-2 flex items-center justify-between gap-4" style="border-color:var(--color-red);background:rgba(192,82,69,0.06)">
          <p style="font-size:0.8125rem;color:var(--color-red)">This will permanently delete the project and all its logs.</p>
          <div class="flex gap-2 flex-shrink-0">
            <button @click="deleteProject" :disabled="deleting" class="btn-danger text-xs py-1.5 px-4">
              <svg v-if="deleting" class="animate-spin" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0z" stroke-opacity="0.3"/><path d="M21 12a9 9 0 0 0-9-9"/></svg>
              Confirm Delete
            </button>
            <button @click="confirmDelete = false" class="btn-ghost text-xs py-1.5 px-4">Cancel</button>
          </div>
        </div>
      </div>

      <div class="ruled mb-8"></div>

      <!-- Log entries header -->
      <div class="flex items-center justify-between mb-6">
        <div class="flex items-center gap-3">
          <h2 style="font-family:var(--font-display);font-size:1.25rem;font-weight:700;color:var(--color-text)">Log Entries</h2>
          <span style="font-family:var(--font-mono);font-size:0.65rem;color:var(--color-text-3)">{{ project.log_count }}</span>
        </div>
        <button v-if="isOwner" @click="showLogForm = !showLogForm" class="btn-primary text-xs py-1.5 px-4">
          <svg width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round">
            <line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/>
          </svg>
          Add Entry
        </button>
      </div>

      <!-- New log form -->
      <Transition name="slide-up">
        <div v-if="showLogForm && isOwner" class="card mb-8" style="border-color:var(--color-border)">
          <h3 style="font-family:var(--font-display);font-size:1rem;font-weight:600;color:var(--color-text)" class="mb-4">New Log Entry</h3>
          <div class="space-y-3">
            <div>
              <label class="label">Title (optional)</label>
              <input v-model="newLogTitle" class="input" style="font-family:var(--font-display)" placeholder="What did you work on?" />
            </div>
            <div>
              <label class="label">Content <span style="color:var(--color-red)">*</span></label>
              <textarea v-model="newLogContent" rows="5" class="input" placeholder="Describe your progress, discoveries, or blockers…"></textarea>
            </div>
            <div>
              <label class="label">Mood</label>
              <div class="flex flex-wrap gap-2">
                <button
                  v-for="m in moods"
                  :key="m"
                  type="button"
                  @click="newLogMood = newLogMood === m ? '' : m"
                  class="px-3 py-1 text-xs border transition-all capitalize"
                  style="font-family:var(--font-mono);border-radius:1px"
                  :style="newLogMood === m ? 'border-color:var(--color-amber);color:var(--color-amber)' : 'border-color:var(--color-border);color:var(--color-text-3)'"
                >{{ moodEmoji[m] }} {{ m }}</button>
              </div>
            </div>
            <div class="flex gap-2 pt-1">
              <button @click="submitLog" :disabled="!newLogContent.trim() || submittingLog" class="btn-primary text-xs py-2 px-5">
                <svg v-if="submittingLog" class="animate-spin" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0z" stroke-opacity="0.3"/><path d="M21 12a9 9 0 0 0-9-9"/></svg>
                Post Entry
              </button>
              <button @click="showLogForm = false" class="btn-ghost text-xs py-2 px-5">Cancel</button>
            </div>
          </div>
        </div>
      </Transition>

      <!-- Log loading -->
      <div v-if="logsLoading && !logs.length" class="space-y-0">
        <div v-for="i in 3" :key="i" class="py-6 border-b" style="border-color:var(--color-border)">
          <div class="h-2.5 rounded w-28 mb-3 animate-pulse" style="background:var(--color-surface-2)"></div>
          <div class="h-4 rounded w-1/2 mb-2 animate-pulse" style="background:var(--color-surface-2)"></div>
          <div class="h-3 rounded w-full animate-pulse" style="background:var(--color-surface-2)"></div>
        </div>
      </div>

      <!-- Empty state -->
      <div v-else-if="!logs.length" class="py-16 text-center">
        <p style="font-family:var(--font-display);font-size:1.125rem;font-style:italic;color:var(--color-text-2)" class="mb-4">No log entries yet.</p>
        <button v-if="isOwner" @click="showLogForm = true" class="btn-primary text-sm">Write the first entry</button>
      </div>

      <!-- Log list -->
      <div v-else>
        <LogEntry
          v-for="log in logs"
          :key="log.id"
          :log="log"
          :is-owner="isOwner"
          :is-staff="auth.isStaff"
          @deleted="onLogDeleted"
          @updated="onLogUpdated"
          @hidden="(updated) => onLogUpdated(updated)"
          @unhidden="(updated) => onLogUpdated(updated)"
        />

        <div v-if="logMeta?.has_next" class="pt-8 text-center">
          <button @click="() => { logPage++; fetchLogs() }" :disabled="logsLoading" class="btn-ghost">
            <svg v-if="logsLoading" class="animate-spin" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0z" stroke-opacity="0.3"/><path d="M21 12a9 9 0 0 0-9-9"/></svg>
            Load more entries
          </button>
        </div>
      </div>
    </div>
  </div>
</template>
