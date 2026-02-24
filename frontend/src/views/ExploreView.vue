<script setup>
import { ref, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import api from '@/api/axios'
import ProjectCard from '@/components/ProjectCard.vue'

const route = useRoute()
const router = useRouter()

const projects = ref([])
const loading = ref(true)
const error = ref('')
const page = ref(1)
const meta = ref(null)
const search = ref(route.query.q || '')
const techFilter = ref(route.query.tech || '')
const statusFilter = ref(route.query.status || '')

async function fetchProjects(reset = false) {
  if (reset) page.value = 1
  loading.value = true
  error.value = ''
  try {
    const params = new URLSearchParams({ page: page.value, per_page: 20 })
    if (search.value) params.set('q', search.value)
    if (techFilter.value) params.set('tech', techFilter.value)
    if (statusFilter.value) params.set('status', statusFilter.value)
    const { data } = await api.get(`/projects/?${params}`)
    if (reset || page.value === 1) {
      projects.value = data.data.items
    } else {
      projects.value.push(...data.data.items)
    }
    meta.value = data.data.meta
  } catch (e) {
    error.value = 'Failed to load projects.'
  } finally {
    loading.value = false
  }
}

onMounted(() => fetchProjects(true))

let debounceTimer
watch([search, techFilter, statusFilter], () => {
  clearTimeout(debounceTimer)
  debounceTimer = setTimeout(() => fetchProjects(true), 350)
})

function onStarred({ id, starred, count }) {
  const p = projects.value.find(x => x.id === id)
  if (p) { p.is_starred = starred; p.star_count = count }
}
</script>

<template>
  <div class="max-w-5xl mx-auto px-5 sm:px-8 py-12">
    <!-- Header -->
    <div class="mb-10">
      <h1 style="font-family:var(--font-display);font-size:2rem;font-weight:700;color:var(--color-text)" class="mb-1">Explore</h1>
      <p style="color:var(--color-text-2);font-size:0.875rem">Discover what developers are building in public.</p>
    </div>

    <!-- Filters -->
    <div class="flex flex-col sm:flex-row gap-3 mb-8">
      <div class="relative flex-1">
        <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" class="absolute left-3 top-1/2 -translate-y-1/2" style="color:var(--color-text-3)">
          <circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/>
        </svg>
        <input
          v-model="search"
          type="search"
          placeholder="Search projects…"
          class="input pl-9"
          style="font-size:0.8125rem"
        />
      </div>
      <input
        v-model="techFilter"
        type="text"
        placeholder="Filter by tech (e.g. Vue)"
        class="input sm:w-52"
        style="font-family:var(--font-mono);font-size:0.75rem"
      />
      <select v-model="statusFilter" class="input sm:w-40" style="font-family:var(--font-mono);font-size:0.75rem;background:var(--color-surface-2)">
        <option value="">All status</option>
        <option value="active">Active</option>
        <option value="completed">Completed</option>
        <option value="archived">Archived</option>
      </select>
    </div>

    <!-- Results count -->
    <div class="flex items-center justify-between mb-4">
      <span v-if="meta" style="font-family:var(--font-mono);font-size:0.65rem;letter-spacing:0.08em;color:var(--color-text-3);text-transform:uppercase">{{ meta.total }} project{{ meta.total !== 1 ? 's' : '' }}</span>
      <div v-else class="h-3 w-20 animate-pulse rounded" style="background:var(--color-surface-2)"></div>
    </div>

    <div class="ruled mb-0"></div>

    <!-- Loading -->
    <div v-if="loading && !projects.length" class="space-y-0">
      <div v-for="i in 5" :key="i" class="py-5 border-b" style="border-color:var(--color-border)">
        <div class="h-2.5 rounded w-32 mb-3 animate-pulse" style="background:var(--color-surface-2)"></div>
        <div class="h-4 rounded w-1/2 mb-2 animate-pulse" style="background:var(--color-surface-2)"></div>
        <div class="h-3 rounded w-full animate-pulse" style="background:var(--color-surface-2)"></div>
      </div>
    </div>

    <!-- Error -->
    <div v-else-if="error" class="py-10 text-center" style="color:var(--color-red);font-size:0.875rem">{{ error }}</div>

    <!-- Empty -->
    <div v-else-if="!projects.length" class="py-16 text-center">
      <p style="font-family:var(--font-display);font-size:1.125rem;font-style:italic;color:var(--color-text-2)">No projects found.</p>
      <p class="mt-2" style="color:var(--color-text-3);font-size:0.8125rem">Try a different search or filter.</p>
    </div>

    <!-- List -->
    <div v-else>
      <ProjectCard
        v-for="project in projects"
        :key="project.id"
        :project="project"
        @starred="onStarred"
      />

      <!-- Load more -->
      <div v-if="meta?.has_next" class="pt-8 text-center">
        <button
          @click="() => { page++; fetchProjects() }"
          :disabled="loading"
          class="btn-ghost"
        >
          <svg v-if="loading" class="animate-spin" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0z" stroke-opacity="0.3"/><path d="M21 12a9 9 0 0 0-9-9"/>
          </svg>
          Load more
        </button>
      </div>
    </div>
  </div>
</template>
