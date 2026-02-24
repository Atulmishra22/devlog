<script setup>
import { ref } from 'vue'
import { useAuthStore } from '@/stores/auth'
import api from '@/api/axios'
import CommentItem from './CommentItem.vue'
import HideLogModal from './HideLogModal.vue'

const props = defineProps({
  log: { type: Object, required: true },
  isOwner: { type: Boolean, default: false },
  isStaff: { type: Boolean, default: false },
})
const emit = defineEmits(['deleted', 'updated', 'hidden', 'unhidden'])

const auth = useAuthStore()
const expanded = ref(false)
const editing = ref(false)
const confirmDelete = ref(false)
const commentText = ref('')
const comments = ref([])
const loadingComments = ref(false)
const submittingComment = ref(false)
const editTitle = ref(props.log.title || '')
const editContent = ref(props.log.content)
const editMood = ref(props.log.mood || '')

// Local reactive count — stays in sync without needing a parent re-fetch
const commentCount = ref(props.log.comment_count ?? 0)

const moodMap = {
  excited:    { emoji: '🚀', label: 'excited',    cls: 'mood-amber' },
  productive: { emoji: '⚡', label: 'productive', cls: 'mood-amber' },
  stuck:      { emoji: '🔧', label: 'stuck',      cls: 'mood-red'   },
  learning:   { emoji: '📚', label: 'learning',   cls: 'mood-blue'  },
  happy:      { emoji: '😊', label: 'happy',      cls: 'mood-green' },
}

function formatDate(iso) {
  return new Date(iso).toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })
}

async function toggleComments() {
  expanded.value = !expanded.value
  if (expanded.value && comments.value.length === 0) {
    loadingComments.value = true
    try {
      const { data } = await api.get(`/comments/log/${props.log.id}`)
      comments.value = data.data.items
    } catch (e) { console.error(e) } finally { loadingComments.value = false }
  }
}

async function postComment() {
  if (!commentText.value.trim() || submittingComment.value) return
  submittingComment.value = true
  try {
    const { data } = await api.post(`/comments/log/${props.log.id}`, { body: commentText.value.trim() })
    comments.value.push(data.data)
    commentCount.value++
    commentText.value = ''
  } catch (e) { console.error(e) } finally { submittingComment.value = false }
}

async function saveEdit() {
  try {
    const { data } = await api.patch(`/logs/${props.log.id}`, {
      title: editTitle.value,
      content: editContent.value,
      mood: editMood.value,
    })
    emit('updated', data.data)
    editing.value = false
  } catch (e) { console.error(e) }
}

async function deleteLog() {
  try {
    await api.delete(`/logs/${props.log.id}`)
    emit('deleted', props.log.id)
  } catch (e) { console.error(e) }
}

// ── Hide modal ───────────────────────────────────────────────────────────
const showHideModal = ref(false)

function staffHideLog() {
  showHideModal.value = true
}

async function handleHideConfirm(reason) {
  showHideModal.value = false
  try {
    const { data } = await api.post(`/moderation/logs/${props.log.id}/hide`, { reason })
    emit('hidden', data.data)
  } catch (e) { alert(e.response?.data?.error || 'Failed to hide') }
}

function handleHideCancel() {
  showHideModal.value = false
}

async function staffUnhideLog() {
  try {
    const { data } = await api.post(`/moderation/logs/${props.log.id}/unhide`)
    emit('unhidden', data.data)
  } catch (e) { alert(e.response?.data?.error || 'Failed to restore') }
}

function onCommentDeleted(id) {
  comments.value = comments.value.filter(c => c.id !== id)
  commentCount.value--
}
</script>

<template>
  <div class="group py-6 border-b" style="border-color:var(--color-border)">
    <!-- Edit mode -->
    <div v-if="editing" class="space-y-3">
      <input v-model="editTitle" placeholder="Entry title (optional)" class="input" style="font-family:var(--font-display);font-size:0.9375rem" />
      <textarea v-model="editContent" rows="5" class="input" placeholder="What did you work on?"></textarea>
      <div class="flex flex-wrap gap-2">
        <button
          v-for="(val, key) in moodMap"
          :key="key"
          @click="editMood = editMood === key ? '' : key"
          class="px-3 py-1 text-xs border transition-all"
          style="font-family:var(--font-mono);border-radius:1px"
          :style="editMood === key ? 'border-color:var(--color-amber);color:var(--color-amber)' : 'border-color:var(--color-border);color:var(--color-text-3)'"
        >{{ val.emoji }} {{ key }}</button>
      </div>
      <div class="flex gap-2 pt-1">
        <button @click="saveEdit" class="btn-primary text-xs py-1.5 px-4">Save</button>
        <button @click="editing = false" class="btn-ghost text-xs py-1.5 px-4">Cancel</button>
      </div>
    </div>

    <!-- Hidden banner (non-staff, non-owner) -->
    <div v-if="log.is_hidden && !isOwner && !isStaff" class="py-4 px-4 border-l-2 flex items-center gap-3" style="border-color:var(--color-red);background:rgba(192,82,69,0.06)">
      <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" style="color:var(--color-red);flex-shrink:0">
        <circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/>
      </svg>
      <p style="font-size:0.8125rem;color:var(--color-red)">This entry was removed by the moderation team.</p>
    </div>

  <!-- Read mode -->
    <div v-else>
      <!-- Header -->
      <div class="flex items-start justify-between gap-4 mb-3">
        <div class="flex-1 min-w-0">
          <!-- Meta row -->
          <div class="flex items-center gap-3 mb-2">
            <span style="font-family:var(--font-mono);font-size:0.6rem;color:var(--color-text-3)">{{ formatDate(log.created_at) }}</span>
            <template v-if="log.mood && moodMap[log.mood]">
              <span style="color:var(--color-border)">·</span>
              <span class="mood-tag" :class="moodMap[log.mood].cls">{{ moodMap[log.mood].emoji }} {{ log.mood }}</span>
            </template>
          </div>
          <h4 v-if="log.title" style="font-family:var(--font-display);font-size:1rem;font-weight:600;color:var(--color-text);line-height:1.3">{{ log.title }}</h4>
          <h4 v-else style="font-family:var(--font-display);font-size:1rem;font-style:italic;color:var(--color-text-3)">Untitled entry</h4>
        </div>

        <!-- Staff / owner action strip -->
        <div class="flex gap-1 opacity-0 group-hover:opacity-100 transition-opacity flex-shrink-0">
          <!-- Staff: hidden badge + restore -->
          <template v-if="isStaff && log.is_hidden">
            <span class="badge mr-1" style="background:rgba(192,82,69,0.15);color:var(--color-red)">hidden</span>
            <button @click="staffUnhideLog" class="p-1.5 transition-opacity hover:opacity-60" style="color:var(--color-green)" title="Restore">
              <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><polyline points="20 6 9 17 4 12"/></svg>
            </button>
          </template>
          <!-- Staff: hide button (only when not already hidden) -->
          <button v-if="isStaff && !log.is_hidden" @click="staffHideLog" class="p-1.5 transition-opacity hover:opacity-60" style="color:var(--color-red)" title="Hide entry">
            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">
              <path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94"/>
              <path d="M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19"/>
              <line x1="1" y1="1" x2="23" y2="23"/>
            </svg>
          </button>
        <!-- Owner actions -->
        <template v-if="isOwner">
          <button @click="editing = true" class="p-1.5 transition-opacity hover:opacity-60" style="color:var(--color-text-3)" title="Edit">
            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">
              <path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/>
              <path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/>
            </svg>
          </button>
          <button @click="confirmDelete = !confirmDelete" class="p-1.5 transition-opacity hover:opacity-60" style="color:var(--color-red)" title="Delete">
            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">
              <polyline points="3 6 5 6 21 6"/><path d="M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6"/>
            </svg>
          </button>
        </template>
        </div>
      </div>

      <!-- Delete confirm -->
      <div v-if="confirmDelete" class="mb-4 px-4 py-3 border-l-2 flex items-center justify-between gap-3" style="border-color:var(--color-red);background:rgba(192,82,69,0.06)">
        <p style="font-size:0.8125rem;color:var(--color-red)">Delete this entry permanently?</p>
        <div class="flex gap-2 flex-shrink-0">
          <button @click="deleteLog" class="btn-danger text-xs py-1 px-3">Delete</button>
          <button @click="confirmDelete = false" class="btn-ghost text-xs py-1 px-3">Cancel</button>
        </div>
      </div>

      <!-- Content -->
      <p style="font-size:0.875rem;line-height:1.8;color:var(--color-text-2)" class="whitespace-pre-wrap mb-4">{{ log.content }}</p>

      <!-- Footer -->
      <div class="flex items-center gap-4 pt-3 border-t" style="border-color:var(--color-border-2)">
        <button
          @click="toggleComments"
          class="flex items-center gap-1.5 transition-opacity hover:opacity-70"
          style="font-family:var(--font-mono);font-size:0.6rem;letter-spacing:0.06em;color:var(--color-text-3)"
        >
          <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">
            <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>
          </svg>
          {{ commentCount }} comment{{ commentCount !== 1 ? 's' : '' }}
          <svg :class="expanded ? 'rotate-180' : ''" class="transition-transform" width="9" height="9" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round">
            <polyline points="6 9 12 15 18 9"/>
          </svg>
        </button>
      </div>

      <!-- Hide modal -->
      <HideLogModal
        :show="showHideModal"
        :log="log"
        @confirm="handleHideConfirm"
        @cancel="handleHideCancel"
      />

      <!-- Comments -->
      <Transition name="slide-up">
        <div v-if="expanded" class="mt-4">
          <div v-if="loadingComments" class="py-4 flex justify-center">
            <svg class="animate-spin" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="color:var(--color-text-3)">
              <path d="M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0z" stroke-opacity="0.3"/><path d="M21 12a9 9 0 0 0-9-9"/>
            </svg>
          </div>
          <div v-else>
            <CommentItem
              v-for="comment in comments"
              :key="comment.id"
              :comment="comment"
              :is-project-owner="isOwner"
              @deleted="onCommentDeleted"
            />
            <p v-if="!comments.length" class="py-3 text-center" style="font-family:var(--font-mono);font-size:0.6rem;letter-spacing:0.08em;color:var(--color-text-3);text-transform:uppercase">No comments yet</p>
          </div>

          <!-- New comment input -->
          <div v-if="auth.isAuthenticated" class="flex gap-2 mt-4">
            <input
              v-model="commentText"
              @keydown.enter="postComment"
              class="input flex-1"
              style="font-size:0.8125rem;padding-top:0.5rem;padding-bottom:0.5rem"
              placeholder="Leave a comment… (Enter)"
            />
            <button
              @click="postComment"
              :disabled="!commentText.trim() || submittingComment"
              class="btn-primary text-xs py-2 px-4"
            >
              <svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round">
                <line x1="22" y1="2" x2="11" y2="13"/><polygon points="22 2 15 22 11 13 2 9 22 2"/>
              </svg>
            </button>
          </div>
        </div>
      </Transition>
    </div>
  </div>
</template>
