<script setup>
import { ref, computed } from 'vue'
import { useAuthStore } from '@/stores/auth'
import api from '@/api/axios'

const props = defineProps({
  comment: { type: Object, required: true },
  isProjectOwner: { type: Boolean, default: false },
})
const emit = defineEmits(['deleted'])

const auth = useAuthStore()
const deleting = ref(false)

const canDelete = computed(() =>
  auth.isAuthenticated &&
  (auth.user?.id === props.comment.author?.id || props.isProjectOwner)
)

function formatDate(iso) {
  const d = new Date(iso)
  return d.toLocaleDateString('en-US', { month: 'short', day: 'numeric' })
}

async function del() {
  if (deleting.value) return
  deleting.value = true
  try {
    await api.delete(`/comments/${props.comment.id}`)
    emit('deleted', props.comment.id)
  } catch (e) {
    console.error(e)
    deleting.value = false
  }
}
</script>

<template>
  <div class="flex gap-3 group py-2.5 border-b" style="border-color:var(--color-border-2)">
    <div class="w-6 h-6 flex items-center justify-center flex-shrink-0 mt-0.5 text-[10px] font-bold" style="font-family:var(--font-mono);background:var(--color-surface-2);color:var(--color-text-2);border-radius:1px">
      {{ (comment.author?.username || '?')[0].toUpperCase() }}
    </div>
    <div class="flex-1 min-w-0">
      <div class="flex items-baseline gap-2.5 mb-1">
        <span style="font-family:var(--font-mono);font-size:0.65rem;font-weight:600;color:var(--color-text-2)">{{ comment.author?.username }}</span>
        <span style="font-family:var(--font-mono);font-size:0.6rem;color:var(--color-text-3)">{{ formatDate(comment.created_at) }}</span>
      </div>
      <p style="font-size:0.8125rem;line-height:1.6;color:var(--color-text-2)">{{ comment.body }}</p>
    </div>
    <button
      v-if="canDelete"
      @click="del"
      class="p-1 opacity-0 group-hover:opacity-100 transition-opacity flex-shrink-0"
      style="color:var(--color-text-3)"
      :disabled="deleting"
    >
      <svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">
        <line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>
      </svg>
    </button>
  </div>
</template>
