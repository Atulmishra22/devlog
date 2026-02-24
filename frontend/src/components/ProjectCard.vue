<script setup>
import { ref, computed } from 'vue'
import { RouterLink } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useRouter } from 'vue-router'
import api from '@/api/axios'

const props = defineProps({
  project: { type: Object, required: true },
})
const emit = defineEmits(['starred'])

const auth = useAuthStore()
const router = useRouter()
const starring = ref(false)

const statusLabel = { active: 'Active', completed: 'Done', archived: 'Archived' }
const statusColor = {
  active:    'color:var(--color-green)',
  completed: 'color:var(--color-blue)',
  archived:  'color:var(--color-text-3)',
}

function formatDate(iso) {
  const d = new Date(iso)
  return d.toLocaleDateString('en-US', { month: 'short', year: 'numeric' })
}

async function toggleStar(e) {
  e.preventDefault()
  if (!auth.isAuthenticated) { router.push('/login'); return }
  if (starring.value) return
  starring.value = true
  try {
    const { data } = await api.post(`/projects/${props.project.id}/star`)
    emit('starred', { id: props.project.id, starred: data.data.starred, count: data.data.star_count })
  } catch (err) { console.error(err) } finally { starring.value = false }
}
</script>

<template>
  <RouterLink :to="`/projects/${project.id}`" class="block group">
    <article class="border-b transition-colors py-5" style="border-color:var(--color-border)">
      <div class="flex items-start justify-between gap-4">
        <div class="flex-1 min-w-0">
          <!-- Meta row -->
          <div class="flex items-center gap-3 mb-2">
            <span style="font-family:var(--font-mono);font-size:0.6rem;letter-spacing:0.08em;text-transform:uppercase" :style="statusColor[project.status]">{{ statusLabel[project.status] }}</span>
            <span style="color:var(--color-border)">·</span>
            <span style="font-family:var(--font-mono);font-size:0.6rem;color:var(--color-text-3)">{{ project.owner?.username }}</span>
            <span style="color:var(--color-border)">·</span>
            <span style="font-family:var(--font-mono);font-size:0.6rem;color:var(--color-text-3)">{{ formatDate(project.created_at) }}</span>
          </div>

          <!-- Title -->
          <h3 style="font-family:var(--font-display);font-size:1.05rem;font-weight:600;color:var(--color-text);line-height:1.3" class="group-hover:underline underline-offset-2 decoration-[var(--color-amber)] transition-all mb-2">{{ project.title }}</h3>

          <!-- Description -->
          <p v-if="project.description" class="line-clamp-2 mb-3" style="font-size:0.8125rem;line-height:1.65;color:var(--color-text-2);max-width:60ch">{{ project.description }}</p>

          <!-- Tech tags -->
          <div v-if="project.tech_stack?.length" class="flex flex-wrap gap-1.5">
            <span v-for="tech in project.tech_stack.slice(0,5)" :key="tech" class="badge">{{ tech }}</span>
            <span v-if="project.tech_stack.length > 5" style="font-family:var(--font-mono);font-size:0.6rem;color:var(--color-text-3)">+{{ project.tech_stack.length - 5 }}</span>
          </div>
        </div>

        <!-- Right: star + log count -->
        <div class="flex flex-col items-end gap-3 flex-shrink-0">
          <button
            @click.prevent="toggleStar"
            :disabled="starring"
            class="flex items-center gap-1.5 transition-opacity hover:opacity-70"
            :style="project.is_starred ? 'color:var(--color-amber)' : 'color:var(--color-text-3)'"
          >
            <svg width="13" height="13" viewBox="0 0 24 24" :fill="project.is_starred ? 'currentColor' : 'none'" stroke="currentColor" stroke-width="2" stroke-linecap="round">
              <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>
            </svg>
            <span style="font-family:var(--font-mono);font-size:0.65rem">{{ project.star_count }}</span>
          </button>
          <div class="flex items-center gap-1.5" style="color:var(--color-text-3)">
            <svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">
              <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
              <polyline points="14 2 14 8 20 8"/>
            </svg>
            <span style="font-family:var(--font-mono);font-size:0.65rem">{{ project.log_count }}</span>
          </div>
        </div>
      </div>
    </article>
  </RouterLink>
</template>
