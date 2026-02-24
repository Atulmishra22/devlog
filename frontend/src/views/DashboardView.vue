<script setup>
import { ref, computed, onMounted } from 'vue'
import { RouterLink } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import api from '@/api/axios'
import ProjectCard from '@/components/ProjectCard.vue'

const auth = useAuthStore()
const projects = ref([])
const loading = ref(true)
const error = ref('')
const filter = ref('all')

const stats = ref({ total: 0, active: 0, completed: 0, total_logs: 0 })

onMounted(async () => {
  try {
    const { data } = await api.get('/projects/mine?per_page=50')
    projects.value = data.data.items
    stats.value.total = data.data.meta.total
    stats.value.active = projects.value.filter(p => p.status === 'active').length
    stats.value.completed = projects.value.filter(p => p.status === 'completed').length
    stats.value.total_logs = projects.value.reduce((s, p) => s + (p.log_count || 0), 0)
  } catch (e) {
    error.value = 'Failed to load projects.'
  } finally {
    loading.value = false
  }
})

const filtered = computed(() => {
  if (filter.value === 'all') return projects.value
  return projects.value.filter(p => p.status === filter.value)
})

function onStarred({ id, starred, count }) {
  const p = projects.value.find(x => x.id === id)
  if (p) { p.is_starred = starred; p.star_count = count }
}
</script>

<template>
  <div class="max-w-5xl mx-auto px-5 sm:px-8 py-12">
    <!-- Header -->
    <div class="flex items-start justify-between gap-4 mb-10">
      <div>
        <div class="flex items-center gap-2 mb-3">
          <div class="w-px h-4" style="background:var(--color-amber)"></div>
          <span style="font-family:var(--font-mono);font-size:0.6rem;letter-spacing:0.12em;color:var(--color-text-3);text-transform:uppercase">{{ auth.user?.username }}</span>
        </div>
        <h1 style="font-family:var(--font-display);font-size:2rem;font-weight:700;color:var(--color-text)">Your Logbook</h1>
      </div>
      <RouterLink to="/projects/create" class="btn-primary py-2 px-5 text-xs whitespace-nowrap">
        <svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round">
          <line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/>
        </svg>
        New Project
      </RouterLink>
    </div>

    <!-- Stats -->
    <div class="grid grid-cols-2 sm:grid-cols-4 gap-px mb-10" style="background:var(--color-border)">
      <div class="px-5 py-4" style="background:var(--color-surface)">
        <div style="font-family:var(--font-mono);font-size:0.6rem;letter-spacing:0.1em;text-transform:uppercase;color:var(--color-text-3)" class="mb-1">Projects</div>
        <div style="font-family:var(--font-display);font-size:1.75rem;font-weight:700;color:var(--color-text)">{{ stats.total }}</div>
      </div>
      <div class="px-5 py-4" style="background:var(--color-surface)">
        <div style="font-family:var(--font-mono);font-size:0.6rem;letter-spacing:0.1em;text-transform:uppercase;color:var(--color-text-3)" class="mb-1">Active</div>
        <div style="font-family:var(--font-display);font-size:1.75rem;font-weight:700;color:var(--color-green)">{{ stats.active }}</div>
      </div>
      <div class="px-5 py-4" style="background:var(--color-surface)">
        <div style="font-family:var(--font-mono);font-size:0.6rem;letter-spacing:0.1em;text-transform:uppercase;color:var(--color-text-3)" class="mb-1">Done</div>
        <div style="font-family:var(--font-display);font-size:1.75rem;font-weight:700;color:var(--color-blue)">{{ stats.completed }}</div>
      </div>
      <div class="px-5 py-4" style="background:var(--color-surface)">
        <div style="font-family:var(--font-mono);font-size:0.6rem;letter-spacing:0.1em;text-transform:uppercase;color:var(--color-text-3)" class="mb-1">Log Entries</div>
        <div style="font-family:var(--font-display);font-size:1.75rem;font-weight:700;color:var(--color-amber)">{{ stats.total_logs }}</div>
      </div>
    </div>

    <!-- Filter tabs -->
    <div class="flex items-center gap-1 mb-8 border-b" style="border-color:var(--color-border)">
      <button
        v-for="tab in [{v:'all',l:'All'},{v:'active',l:'Active'},{v:'completed',l:'Completed'},{v:'archived',l:'Archived'}]"
        :key="tab.v"
        @click="filter = tab.v"
        class="px-4 py-2.5 transition-colors relative"
        style="font-family:var(--font-mono);font-size:0.65rem;letter-spacing:0.08em;text-transform:uppercase"
        :style="filter === tab.v ? 'color:var(--color-amber)' : 'color:var(--color-text-3)'"
      >
        {{ tab.l }}
        <div v-if="filter === tab.v" class="absolute bottom-[-1px] left-0 right-0 h-px" style="background:var(--color-amber)"></div>
      </button>
    </div>

    <!-- Loading -->
    <div v-if="loading" class="space-y-0">
      <div v-for="i in 4" :key="i" class="py-5 border-b" style="border-color:var(--color-border)">
        <div class="h-3 rounded w-24 mb-3 animate-pulse" style="background:var(--color-surface-2)"></div>
        <div class="h-4 rounded w-2/3 mb-2 animate-pulse" style="background:var(--color-surface-2)"></div>
        <div class="h-3 rounded w-full animate-pulse" style="background:var(--color-surface-2)"></div>
      </div>
    </div>

    <!-- Error -->
    <div v-else-if="error" class="py-10 text-center" style="color:var(--color-red);font-size:0.875rem">{{ error }}</div>

    <!-- Empty -->
    <div v-else-if="!filtered.length" class="py-16 text-center">
      <p style="font-family:var(--font-display);font-size:1.25rem;font-style:italic;color:var(--color-text-2)" class="mb-4">No projects yet.</p>
      <RouterLink to="/projects/create" class="btn-primary text-sm">Start your first project</RouterLink>
    </div>

    <!-- Project list -->
    <div v-else>
      <ProjectCard
        v-for="project in filtered"
        :key="project.id"
        :project="project"
        @starred="onStarred"
      />
    </div>
  </div>
</template>
