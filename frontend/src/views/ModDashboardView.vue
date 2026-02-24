<script setup>
import { ref, reactive, onMounted, watch } from 'vue'
import api from '@/api/axios'
import ConfirmModal from '@/components/ConfirmModal.vue'
import HideLogModal from '@/components/HideLogModal.vue'

// ── Confirm modal ─────────────────────────────────────────────────────────
const modal = reactive({ show: false, title: '', message: '', onConfirm: null })
function askConfirm(title, message, onConfirm) {
  modal.title = title
  modal.message = message
  modal.onConfirm = onConfirm
  modal.show = true
}
function handleModalConfirm() {
  modal.show = false
  modal.onConfirm?.()
}
function handleModalCancel() {
  modal.show = false
}

const tab = ref('queue')

// ── Queue (hidden logs) ───────────────────────────────────────────────────
const queue = ref([])
const queueMeta = ref(null)
const queuePage = ref(1)
const queueLoading = ref(false)

async function loadQueue(reset = false) {
  if (reset) queuePage.value = 1
  queueLoading.value = true
  try {
    const { data } = await api.get(`/moderation/queue?page=${queuePage.value}`)
    queue.value = data.data.items
    queueMeta.value = data.data.meta
  } catch (e) { console.error(e) } finally { queueLoading.value = false }
}

async function unhideLog(log) {
  try { await api.post(`/moderation/logs/${log.id}/unhide`); await loadQueue(true) }
  catch (e) { alert(e.response?.data?.error || 'Failed') }
}

// Restore from the Recent Logs tab — mutate in-place for instant feedback
async function unhideFromLogs(log) {
  try {
    await api.post(`/moderation/logs/${log.id}/unhide`)
    const target = logs.value.find(l => l.id === log.id)
    if (target) { target.is_hidden = false; target.hidden_reason = null }
  } catch (e) { alert(e.response?.data?.error || 'Failed') }
}

async function modDeleteLog(log) {
  askConfirm(
    'Delete Log Entry',
    'Permanently delete this log entry? This cannot be undone.',
    async () => {
      try { await api.delete(`/moderation/logs/${log.id}`); await loadQueue(true) }
      catch (e) { alert(e.response?.data?.error || 'Failed') }
    }
  )
}

// ── Recent Logs ───────────────────────────────────────────────────────────
const logs = ref([])
const logsMeta = ref(null)
const logsPage = ref(1)
const logsLoading = ref(false)
const expandedLog = ref(null)

async function loadLogs(reset = false) {
  if (reset) logsPage.value = 1
  logsLoading.value = true
  try {
    const { data } = await api.get(`/moderation/logs?page=${logsPage.value}&per_page=15`)
    logs.value = reset ? data.data.items : [...logs.value, ...data.data.items]
    logsMeta.value = data.data.meta
  } catch (e) { console.error(e) } finally { logsLoading.value = false }
}

// ── Hide Log Modal ───────────────────────────────────────────────────────
const hideModal = reactive({ show: false, log: null })

function hideLog(log) {
  hideModal.log = log
  hideModal.show = true
}

async function handleHideConfirm(reason) {
  hideModal.show = false
  try {
    await api.post(`/moderation/logs/${hideModal.log.id}/hide`, { reason })
    const target = logs.value.find(l => l.id === hideModal.log.id)
    if (target) { target.is_hidden = true; target.hidden_reason = reason }
  } catch (e) { alert(e.response?.data?.error || 'Failed') }
}

function handleHideCancel() {
  hideModal.show = false
}

async function deleteLog(log) {
  askConfirm(
    'Delete Log Entry',
    'Permanently delete this entry? This cannot be undone.',
    async () => {
      try { await api.delete(`/moderation/logs/${log.id}`); await loadLogs(true) }
      catch (e) { alert(e.response?.data?.error || 'Failed') }
    }
  )
}

// ── Recent Comments ───────────────────────────────────────────────────────
const comments = ref([])
const commentsMeta = ref(null)
const commentsPage = ref(1)
const commentsLoading = ref(false)

async function loadComments(reset = false) {
  if (reset) commentsPage.value = 1
  commentsLoading.value = true
  try {
    const { data } = await api.get(`/moderation/comments?page=${commentsPage.value}&per_page=20`)
    comments.value = reset ? data.data.items : [...comments.value, ...data.data.items]
    commentsMeta.value = data.data.meta
  } catch (e) { console.error(e) } finally { commentsLoading.value = false }
}

async function deleteComment(c) {
  askConfirm(
    'Delete Comment',
    'Permanently delete this comment? This cannot be undone.',
    async () => {
      try { await api.delete(`/moderation/comments/${c.id}`); await loadComments(true) }
      catch (e) { alert(e.response?.data?.error || 'Failed') }
    }
  )
}

// ── Init ──────────────────────────────────────────────────────────────────
onMounted(() => loadQueue(true))

watch(tab, (val) => {
  if (val === 'queue' && !queue.value.length) loadQueue(true)
  if (val === 'logs' && !logs.value.length) loadLogs(true)
  if (val === 'comments' && !comments.value.length) loadComments(true)
})

function formatDate(iso) {
  if (!iso) return '—'
  return new Date(iso).toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })
}
function excerpt(text, n = 120) {
  if (!text) return ''
  return text.length > n ? text.slice(0, n) + '…' : text
}
</script>

<template>
  <div class="max-w-5xl mx-auto px-5 sm:px-8 py-12">
    <!-- Header -->
    <div class="mb-10">
      <div class="flex items-center gap-2 mb-3">
        <div class="w-px h-4" style="background:var(--color-blue)"></div>
        <span style="font-family:var(--font-mono);font-size:0.6rem;letter-spacing:0.12em;color:var(--color-text-3);text-transform:uppercase">Moderator Panel</span>
        <span class="badge ml-1" style="background:rgba(93,141,176,0.15);color:var(--color-blue)">Mod</span>
      </div>
      <h1 style="font-family:var(--font-display);font-size:2rem;font-weight:700;color:var(--color-text)">Moderation Queue</h1>
      <p style="color:var(--color-text-2);font-size:0.875rem" class="mt-1">Review and manage community content quality.</p>
    </div>

    <!-- Tab bar -->
    <div class="flex items-center gap-1 mb-8 border-b" style="border-color:var(--color-border)">
      <button v-for="t in [{v:'queue',l:'Hidden Queue'},{v:'logs',l:'Recent Logs'},{v:'comments',l:'Recent Comments'}]"
        :key="t.v" @click="tab = t.v"
        class="px-4 py-2.5 relative transition-colors"
        style="font-family:var(--font-mono);font-size:0.65rem;letter-spacing:0.08em;text-transform:uppercase"
        :style="tab === t.v ? 'color:var(--color-blue)' : 'color:var(--color-text-3)'"
      >
        <span class="flex items-center gap-1.5">
          {{ t.l }}
          <span v-if="t.v === 'queue' && queue.length" class="inline-flex items-center justify-center w-4 h-4 text-[9px]" style="background:var(--color-red);color:white;border-radius:50%;font-family:var(--font-mono)">{{ queue.length }}</span>
        </span>
        <div v-if="tab === t.v" class="absolute bottom-[-1px] left-0 right-0 h-px" style="background:var(--color-blue)"></div>
      </button>
    </div>

    <!-- ── Hidden Queue ── -->
    <div v-if="tab === 'queue'">
      <div v-if="queueLoading && !queue.length" class="space-y-0">
        <div v-for="i in 4" :key="i" class="py-5 border-b" style="border-color:var(--color-border)">
          <div class="h-3 rounded w-48 mb-2 animate-pulse" style="background:var(--color-surface-2)"></div>
          <div class="h-2 rounded w-full animate-pulse" style="background:var(--color-surface-2)"></div>
        </div>
      </div>
      <div v-else-if="!queue.length" class="py-16 text-center">
        <svg class="mx-auto mb-4" width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" style="color:var(--color-green)">
          <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/>
        </svg>
        <p style="font-family:var(--font-display);font-size:1.125rem;font-style:italic;color:var(--color-text-2)">Queue is clear.</p>
        <p style="font-size:0.8125rem;color:var(--color-text-3)" class="mt-1">No hidden log entries to review.</p>
      </div>
      <div v-else>
        <div class="ruled mb-0"></div>
        <div v-for="log in queue" :key="log.id" class="py-5 border-b" style="border-color:var(--color-border)">
          <div class="flex items-start justify-between gap-4">
            <div class="flex-1 min-w-0">
              <div class="flex items-center gap-2 mb-2 flex-wrap">
                <span class="badge" style="background:rgba(192,82,69,0.15);color:var(--color-red)">hidden</span>
                <span style="font-family:var(--font-mono);font-size:0.6rem;color:var(--color-text-3)">@{{ log.owner_username }} · {{ log.project_title }}</span>
                <span style="font-family:var(--font-mono);font-size:0.6rem;color:var(--color-text-3)">· hidden {{ formatDate(log.hidden_at) }}</span>
              </div>
              <h4 style="font-family:var(--font-display);font-size:0.9375rem;font-weight:600;color:var(--color-text)" class="mb-1">{{ log.title || 'Untitled entry' }}</h4>
              <p style="font-size:0.8125rem;color:var(--color-text-2);line-height:1.7">{{ excerpt(log.content) }}</p>
              <p v-if="log.hidden_reason" class="mt-2" style="font-size:0.75rem;color:var(--color-red)">Reason: {{ log.hidden_reason }}</p>
            </div>
            <div class="flex flex-col gap-1.5 flex-shrink-0">
              <button @click="unhideLog(log)" class="btn-ghost-green text-xs py-1.5 px-3">Restore</button>
              <button @click="modDeleteLog(log)" class="btn-danger text-xs py-1.5 px-3">Delete</button>
            </div>
          </div>
        </div>
        <div v-if="queueMeta?.has_next" class="pt-6 text-center">
          <button @click="queuePage++; loadQueue()" class="btn-ghost text-sm">Load more</button>
        </div>
      </div>
    </div>

    <!-- ── Recent Logs ── -->
    <div v-else-if="tab === 'logs'">
      <div v-if="logsLoading && !logs.length" class="space-y-0">
        <div v-for="i in 5" :key="i" class="py-5 border-b" style="border-color:var(--color-border)">
          <div class="h-3 rounded w-40 mb-2 animate-pulse" style="background:var(--color-surface-2)"></div>
          <div class="h-2 rounded w-full animate-pulse" style="background:var(--color-surface-2)"></div>
        </div>
      </div>
      <div v-else>
        <div class="ruled mb-0"></div>
        <div v-for="log in logs" :key="log.id" class="py-4 border-b" style="border-color:var(--color-border)">
          <div class="flex items-start justify-between gap-4">
            <div class="flex-1 min-w-0">
              <div class="flex items-center gap-2 mb-1.5 flex-wrap">
                <span v-if="log.is_hidden" class="badge" style="background:rgba(192,82,69,0.15);color:var(--color-red)">hidden</span>
                <span style="font-family:var(--font-mono);font-size:0.6rem;color:var(--color-text-3)">@{{ log.owner_username }} · {{ log.project_title }} · {{ formatDate(log.created_at) }}</span>
              </div>
              <h4 style="font-family:var(--font-display);font-size:0.9375rem;font-weight:600;color:var(--color-text)" class="mb-1">{{ log.title || 'Untitled entry' }}</h4>
              <p style="font-size:0.8125rem;color:var(--color-text-2)">{{ excerpt(log.content, 100) }}</p>
            </div>
            <div class="flex flex-col gap-1.5 flex-shrink-0">
              <button v-if="!log.is_hidden" @click="hideLog(log)" class="btn-ghost-red text-xs py-1.5 px-3">Hide</button>
              <button v-else @click="unhideFromLogs(log)" class="btn-ghost-green text-xs py-1.5 px-3">Restore</button>
              <button @click="deleteLog(log)" class="btn-danger text-xs py-1.5 px-3">Delete</button>
            </div>
          </div>
        </div>
        <div v-if="logsMeta?.has_next" class="pt-6 text-center">
          <button @click="logsPage++; loadLogs()" :disabled="logsLoading" class="btn-ghost text-sm">Load more</button>
        </div>
      </div>
    </div>

    <!-- ── Recent Comments ── -->
    <div v-else-if="tab === 'comments'">
      <div v-if="commentsLoading && !comments.length" class="space-y-0">
        <div v-for="i in 5" :key="i" class="py-3 border-b" style="border-color:var(--color-border)">
          <div class="h-2.5 rounded w-32 mb-2 animate-pulse" style="background:var(--color-surface-2)"></div>
          <div class="h-2 rounded w-full animate-pulse" style="background:var(--color-surface-2)"></div>
        </div>
      </div>
      <div v-else>
        <div class="ruled mb-0"></div>
        <div v-for="c in comments" :key="c.id" class="flex items-start gap-3 py-3 border-b group" style="border-color:var(--color-border)">
          <div class="flex-1 min-w-0">
            <div class="flex items-center gap-2 mb-1 flex-wrap">
              <span style="font-family:var(--font-mono);font-size:0.65rem;font-weight:600;color:var(--color-text-2)">@{{ c.author?.username }}</span>
              <span style="font-family:var(--font-mono);font-size:0.6rem;color:var(--color-text-3)">· on "{{ c.project_title }}" · {{ formatDate(c.created_at) }}</span>
            </div>
            <p style="font-size:0.8125rem;color:var(--color-text-2);line-height:1.6">{{ c.body }}</p>
          </div>
          <button @click="deleteComment(c)" class="p-1.5 opacity-0 group-hover:opacity-100 transition-opacity flex-shrink-0" style="color:var(--color-red)" title="Delete comment">
            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">
              <polyline points="3 6 5 6 21 6"/><path d="M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6"/>
            </svg>
          </button>
        </div>
        <div v-if="commentsMeta?.has_next" class="pt-6 text-center">
          <button @click="commentsPage++; loadComments()" :disabled="commentsLoading" class="btn-ghost text-sm">Load more</button>
        </div>
      </div>
    </div>

    <ConfirmModal
      :show="modal.show"
      :title="modal.title"
      :message="modal.message"
      @confirm="handleModalConfirm"
      @cancel="handleModalCancel"
    />

    <HideLogModal
      :show="hideModal.show"
      :log="hideModal.log"
      @confirm="handleHideConfirm"
      @cancel="handleHideCancel"
    />
  </div>
</template>
