<script setup>
import { ref, reactive, onMounted, watch } from 'vue'
import { useAuthStore } from '@/stores/auth'
import api from '@/api/axios'
import ConfirmModal from '@/components/ConfirmModal.vue'
import SuspendUserModal from '@/components/SuspendUserModal.vue'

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

const auth = useAuthStore()
const tab = ref('overview')

// ── Stats ─────────────────────────────────────────────────────────────────
const stats = ref(null)
const statsLoading = ref(false)

async function loadStats() {
  statsLoading.value = true
  try { const { data } = await api.get('/admin/stats'); stats.value = data.data }
  catch (e) { console.error(e) } finally { statsLoading.value = false }
}

// ── Users ─────────────────────────────────────────────────────────────────
const users = ref([])
const usersMeta = ref(null)
const usersPage = ref(1)
const userSearch = ref('')
const usersLoading = ref(false)
const userError = ref('')
let searchTimer = null

async function loadUsers(reset = false) {
  if (reset) usersPage.value = 1
  usersLoading.value = true
  userError.value = ''
  try {
    const { data } = await api.get(`/admin/users?page=${usersPage.value}&per_page=15&q=${userSearch.value}`)
    users.value = data.data.items
    usersMeta.value = data.data.meta
  } catch (e) { userError.value = 'Failed to load users.' } finally { usersLoading.value = false }
}

watch(userSearch, () => {
  clearTimeout(searchTimer)
  searchTimer = setTimeout(() => loadUsers(true), 300)
})

// ── Suspend modal ─────────────────────────────────────────────────────────
const suspendModal = reactive({ show: false, user: null, fromDetail: false })

function suspendUser(u) {
  suspendModal.user = u
  suspendModal.fromDetail = false
  suspendModal.show = true
}

async function activateUser(u) {
  try { await api.patch(`/admin/users/${u.id}/activate`); await loadUsers() }
  catch (e) { alert(e.response?.data?.error || 'Failed') }
}

async function deleteUser(u) {
  askConfirm(
    'Delete User',
    `Permanently delete @${u.username}? This deletes all their projects and logs.`,
    async () => {
      try { await api.delete(`/admin/users/${u.id}`); await loadUsers() }
      catch (e) { alert(e.response?.data?.error || 'Failed') }
    }
  )
}

async function setRole(u, role) {
  try {
    await api.patch(`/admin/users/${u.id}/set-role`, { role })
    await loadUsers()
  } catch (e) { alert(e.response?.data?.error || 'Failed') }
}

// ── Content ───────────────────────────────────────────────────────────────
const projects = ref([])
const projPage = ref(1)
const projMeta = ref(null)
const projLoading = ref(false)

async function loadProjects(reset = false) {
  if (reset) projPage.value = 1
  projLoading.value = true
  try {
    const { data } = await api.get(`/projects/?page=${projPage.value}&per_page=10`)
    projects.value = reset ? data.data.items : [...projects.value, ...data.data.items]
    projMeta.value = data.data.meta
  } catch (e) { console.error(e) } finally { projLoading.value = false }
}

async function adminDeleteProject(p) {
  askConfirm(
    'Delete Project',
    `Delete "${p.title}" and all its logs? This cannot be undone.`,
    async () => {
      try { await api.delete(`/admin/projects/${p.id}`); await loadProjects(true) }
      catch (e) { alert(e.response?.data?.error || 'Failed') }
    }
  )
}

// ── Announcements ─────────────────────────────────────────────────────────
const announcements = ref([])
const annForm = reactive({ title: '', body: '' })
const annLoading = ref(false)
const annError = ref('')

async function loadAnnouncements() {
  try { const { data } = await api.get('/admin/announcements'); announcements.value = data.data }
  catch (e) { console.error(e) }
}

async function postAnnouncement() {
  if (!annForm.title.trim() || !annForm.body.trim()) { annError.value = 'Title and body required.'; return }
  annLoading.value = true; annError.value = ''
  try {
    await api.post('/admin/announcements', { title: annForm.title, body: annForm.body })
    annForm.title = ''; annForm.body = ''
    await loadAnnouncements()
  } catch (e) { annError.value = e.response?.data?.error || 'Failed' }
  finally { annLoading.value = false }
}

async function deleteAnnouncement(a) {
  try { await api.delete(`/admin/announcements/${a.id}`); await loadAnnouncements() }
  catch (e) { alert('Failed') }
}

// ── Init ──────────────────────────────────────────────────────────────────
onMounted(async () => {
  await loadStats()
})

watch(tab, (val) => {
  if (val === 'users' && !users.value.length) loadUsers()
  if (val === 'content' && !projects.value.length) loadProjects(true)
  if (val === 'announcements' && !announcements.value.length) loadAnnouncements()
})

function formatDate(iso) {
  if (!iso) return '—'
  return new Date(iso).toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })
}
function roleColor(name) {
  return name === 'admin' ? 'color:var(--color-amber)' : name === 'moderator' ? 'color:var(--color-blue)' : 'color:var(--color-text-3)'
}

// ── User detail modal ─────────────────────────────────────────────────────
const selectedUser = ref(null)
function openUserDetail(u) { selectedUser.value = { ...u } }
function closeUserDetail() { selectedUser.value = null }

// Actions that update both the list AND the open modal
function suspendUserModal(u) {
  suspendModal.user = u
  suspendModal.fromDetail = true
  suspendModal.show = true
}

async function handleSuspendConfirm(reason) {
  const u = suspendModal.user
  suspendModal.show = false
  try {
    const { data } = await api.patch(`/admin/users/${u.id}/suspend`, { reason })
    if (suspendModal.fromDetail && selectedUser.value?.id === u.id) selectedUser.value = data.data
    await loadUsers()
  } catch (e) { alert(e.response?.data?.error || 'Failed') }
}

function handleSuspendCancel() {
  suspendModal.show = false
}

async function activateUserModal(u) {
  try {
    const { data } = await api.patch(`/admin/users/${u.id}/activate`)
    if (selectedUser.value?.id === u.id) selectedUser.value = data.data
    await loadUsers()
  } catch (e) { alert(e.response?.data?.error || 'Failed') }
}

async function setRoleModal(u, role) {
  try {
    const { data } = await api.patch(`/admin/users/${u.id}/set-role`, { role })
    if (selectedUser.value?.id === u.id) selectedUser.value = data.data
    await loadUsers()
  } catch (e) { alert(e.response?.data?.error || 'Failed') }
}

async function deleteUserModal(u) {
  closeUserDetail()
  askConfirm(
    'Delete User',
    `Permanently delete @${u.username}? This deletes all their projects and logs.`,
    async () => {
      try { await api.delete(`/admin/users/${u.id}`); await loadUsers() }
      catch (e) { alert(e.response?.data?.error || 'Failed') }
    }
  )
}
</script>

<template>
  <div class="max-w-5xl mx-auto px-5 sm:px-8 py-12">
    <!-- Header -->
    <div class="flex items-start justify-between gap-4 mb-10">
      <div>
        <div class="flex items-center gap-2 mb-3">
          <div class="w-px h-4" style="background:var(--color-amber)"></div>
          <span style="font-family:var(--font-mono);font-size:0.6rem;letter-spacing:0.12em;color:var(--color-text-3);text-transform:uppercase">Admin Panel</span>
          <span class="badge ml-1" style="background:rgba(212,152,40,0.15);color:var(--color-amber)">Admin</span>
        </div>
        <h1 style="font-family:var(--font-display);font-size:2rem;font-weight:700;color:var(--color-text)">System Control</h1>
        <p style="color:var(--color-text-2);font-size:0.875rem" class="mt-1">Full platform access &mdash; {{ auth.user?.username }}</p>
      </div>
    </div>

    <!-- Tab bar -->
    <div class="flex items-center gap-1 mb-8 border-b" style="border-color:var(--color-border)">
      <button v-for="t in [{v:'overview',l:'Overview'},{v:'users',l:'Users'},{v:'content',l:'Content'},{v:'announcements',l:'Announcements'}]"
        :key="t.v" @click="tab = t.v"
        class="px-4 py-2.5 relative transition-colors"
        style="font-family:var(--font-mono);font-size:0.65rem;letter-spacing:0.08em;text-transform:uppercase"
        :style="tab === t.v ? 'color:var(--color-amber)' : 'color:var(--color-text-3)'"
      >
        {{ t.l }}
        <div v-if="tab === t.v" class="absolute bottom-[-1px] left-0 right-0 h-px" style="background:var(--color-amber)"></div>
      </button>
    </div>

    <!-- ── Overview ── -->
    <div v-if="tab === 'overview'">
      <div v-if="statsLoading" class="grid grid-cols-2 sm:grid-cols-4 gap-px" style="background:var(--color-border)">
        <div v-for="i in 8" :key="i" class="px-5 py-4" style="background:var(--color-surface)">
          <div class="h-2 rounded w-16 mb-3 animate-pulse" style="background:var(--color-surface-2)"></div>
          <div class="h-8 rounded w-12 animate-pulse" style="background:var(--color-surface-2)"></div>
        </div>
      </div>
      <div v-else-if="stats" class="space-y-8">
        <!-- Users stats -->
        <div>
          <p class="label mb-3">Users</p>
          <div class="grid grid-cols-3 gap-px" style="background:var(--color-border)">
            <div class="px-5 py-4" style="background:var(--color-surface)">
              <div class="label mb-1">Total</div>
              <div style="font-family:var(--font-display);font-size:2rem;font-weight:700;color:var(--color-text)">{{ stats.users.total }}</div>
            </div>
            <div class="px-5 py-4" style="background:var(--color-surface)">
              <div class="label mb-1">Active</div>
              <div style="font-family:var(--font-display);font-size:2rem;font-weight:700;color:var(--color-green)">{{ stats.users.active }}</div>
            </div>
            <div class="px-5 py-4" style="background:var(--color-surface)">
              <div class="label mb-1">Suspended</div>
              <div style="font-family:var(--font-display);font-size:2rem;font-weight:700;color:var(--color-red)">{{ stats.users.suspended }}</div>
            </div>
          </div>
        </div>
        <!-- Projects & Logs -->
        <div>
          <p class="label mb-3">Content</p>
          <div class="grid grid-cols-2 sm:grid-cols-4 gap-px" style="background:var(--color-border)">
            <div class="px-5 py-4" style="background:var(--color-surface)">
              <div class="label mb-1">Projects</div>
              <div style="font-family:var(--font-display);font-size:2rem;font-weight:700;color:var(--color-text)">{{ stats.projects.total }}</div>
            </div>
            <div class="px-5 py-4" style="background:var(--color-surface)">
              <div class="label mb-1">Public</div>
              <div style="font-family:var(--font-display);font-size:2rem;font-weight:700;color:var(--color-blue)">{{ stats.projects.public }}</div>
            </div>
            <div class="px-5 py-4" style="background:var(--color-surface)">
              <div class="label mb-1">Log Entries</div>
              <div style="font-family:var(--font-display);font-size:2rem;font-weight:700;color:var(--color-amber)">{{ stats.logs.total }}</div>
            </div>
            <div class="px-5 py-4" style="background:var(--color-surface)">
              <div class="label mb-1">Hidden Logs</div>
              <div style="font-family:var(--font-display);font-size:2rem;font-weight:700;" :style="stats.logs.hidden > 0 ? 'color:var(--color-red)' : 'color:var(--color-text-3)'">{{ stats.logs.hidden }}</div>
            </div>
          </div>
        </div>
        <div class="flex gap-3 pt-2">
          <button @click="tab = 'users'" class="btn-ghost text-xs py-2 px-5">Manage Users →</button>
          <button @click="tab = 'content'" class="btn-ghost text-xs py-2 px-5">Review Content →</button>
        </div>
      </div>
    </div>

    <!-- ── Users ── -->
    <div v-else-if="tab === 'users'">
      <div class="flex items-center gap-3 mb-6">
        <input v-model="userSearch" class="input flex-1" placeholder="Search username or email…" style="max-width:340px" />
        <button @click="loadUsers(true)" class="btn-ghost text-xs py-2 px-4">Refresh</button>
      </div>
      <div v-if="userError" class="mb-4 px-4 py-3 border-l-2" style="border-color:var(--color-red)">
        <span style="font-size:0.8125rem;color:var(--color-red)">{{ userError }}</span>
      </div>
      <div v-if="usersLoading && !users.length" class="space-y-0">
        <div v-for="i in 5" :key="i" class="py-4 border-b" style="border-color:var(--color-border)">
          <div class="h-3 rounded w-32 mb-2 animate-pulse" style="background:var(--color-surface-2)"></div>
          <div class="h-2 rounded w-64 animate-pulse" style="background:var(--color-surface-2)"></div>
        </div>
      </div>
      <div v-else>
        <div class="ruled mb-0"></div>
        <div
          v-for="u in users" :key="u.id"
          class="flex items-start justify-between gap-4 py-4 border-b cursor-pointer transition-colors hover:bg-[var(--color-surface)]"
          style="border-color:var(--color-border)"
          @click="openUserDetail(u)"
        >
          <div class="flex-1 min-w-0">
            <div class="flex items-center gap-2 flex-wrap mb-1">
              <span style="font-family:var(--font-display);font-weight:600;color:var(--color-text);font-size:0.9375rem">{{ u.username }}</span>
              <span v-for="r in u.roles" :key="r" class="badge text-[10px]" :style="roleColor(r)">{{ r }}</span>
              <span v-if="u.is_suspended" class="badge text-[10px]" style="background:rgba(192,82,69,0.15);color:var(--color-red)">suspended</span>
            </div>
            <p style="font-family:var(--font-mono);font-size:0.6rem;color:var(--color-text-3)">{{ u.email }} · joined {{ formatDate(u.created_at) }} · {{ u.project_count }} projects</p>
            <p v-if="u.suspended_reason" class="mt-1" style="font-size:0.75rem;color:var(--color-red)">Reason: {{ u.suspended_reason }}</p>
          </div>
          <div class="flex items-center gap-1.5 flex-shrink-0 flex-wrap justify-end">
            <!-- Role toggle -->
            <template v-if="!u.roles.includes('admin')">
              <button v-if="!u.roles.includes('moderator')" @click.stop="setRoleModal(u, 'moderator')" class="px-2.5 py-1 text-[11px] border transition-all" style="border-radius:1px;font-family:var(--font-mono);border-color:var(--color-blue);color:var(--color-blue)">+ Mod</button>
              <button v-else @click.stop="setRoleModal(u, 'user')" class="px-2.5 py-1 text-[11px] border transition-all" style="border-radius:1px;font-family:var(--font-mono);border-color:var(--color-border);color:var(--color-text-3)">− Mod</button>
            </template>
            <!-- Suspend/Activate -->
            <button v-if="!u.is_suspended && !u.roles.includes('admin')" @click.stop="suspendUserModal(u)" class="btn-danger text-[11px] py-1 px-3">Suspend</button>
            <button v-else-if="u.is_suspended" @click.stop="activateUserModal(u)" class="btn-ghost-green text-[11px] py-1 px-3">Activate</button>
            <!-- Delete -->
            <button v-if="!u.roles.includes('admin')" @click.stop="deleteUserModal(u)" class="p-1.5 transition-opacity hover:opacity-60" style="color:var(--color-red)" title="Delete user">
              <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><polyline points="3 6 5 6 21 6"/><path d="M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6"/></svg>
            </button>
          </div>
        </div>
        <!-- Pagination -->
        <div v-if="usersMeta" class="flex items-center justify-between mt-6">
          <span style="font-family:var(--font-mono);font-size:0.6rem;color:var(--color-text-3)">{{ usersMeta.total }} total users</span>
          <div class="flex gap-2">
            <button :disabled="usersPage === 1" @click="usersPage--; loadUsers()" class="btn-ghost text-xs py-1.5 px-3" :class="usersPage === 1 ? 'opacity-30' : ''">Prev</button>
            <span style="font-family:var(--font-mono);font-size:0.65rem;color:var(--color-text-2)" class="flex items-center px-2">{{ usersPage }} / {{ usersMeta.pages }}</span>
            <button :disabled="!usersMeta.has_next" @click="usersPage++; loadUsers()" class="btn-ghost text-xs py-1.5 px-3" :class="!usersMeta.has_next ? 'opacity-30' : ''">Next</button>
          </div>
        </div>
      </div>
    </div>

    <!-- ── Content ── -->
    <div v-else-if="tab === 'content'">
      <p class="label mb-4">All Public Projects — admin can delete any that violate guidelines</p>
      <div v-if="projLoading && !projects.length" class="space-y-0">
        <div v-for="i in 5" :key="i" class="py-4 border-b" style="border-color:var(--color-border)">
          <div class="h-3 rounded w-40 mb-2 animate-pulse" style="background:var(--color-surface-2)"></div>
          <div class="h-2 rounded w-3/4 animate-pulse" style="background:var(--color-surface-2)"></div>
        </div>
      </div>
      <div v-else>
        <div class="ruled mb-0"></div>
        <div v-for="p in projects" :key="p.id" class="flex items-start justify-between gap-4 py-4 border-b" style="border-color:var(--color-border)">
          <div class="flex-1 min-w-0">
            <RouterLink :to="`/projects/${p.id}`" style="font-family:var(--font-display);font-weight:600;color:var(--color-text);font-size:0.9375rem" class="hover:underline underline-offset-2 decoration-[var(--color-amber)]">{{ p.title }}</RouterLink>
            <p style="font-family:var(--font-mono);font-size:0.6rem;color:var(--color-text-3)" class="mt-1">by @{{ p.owner?.username }} · {{ p.log_count }} logs · {{ formatDate(p.created_at) }}</p>
          </div>
          <button @click="adminDeleteProject(p)" class="btn-danger text-xs py-1.5 px-3 flex-shrink-0">Delete</button>
        </div>
        <div v-if="projMeta?.has_next" class="pt-6 text-center">
          <button @click="projPage++; loadProjects()" :disabled="projLoading" class="btn-ghost text-sm">Load more</button>
        </div>
      </div>
    </div>

    <!-- ── Announcements ── -->
    <div v-else-if="tab === 'announcements'">
      <div class="card mb-8" style="border-color:var(--color-border)">
        <h3 style="font-family:var(--font-display);font-size:1rem;font-weight:600;color:var(--color-text)" class="mb-4">Post New Announcement</h3>
        <div v-if="annError" class="mb-4 px-3 py-2 border-l-2" style="border-color:var(--color-red);background:rgba(192,82,69,0.06)">
          <span style="font-size:0.8125rem;color:var(--color-red)">{{ annError }}</span>
        </div>
        <div class="space-y-4">
          <div>
            <label class="label">Title</label>
            <input v-model="annForm.title" class="input" placeholder="Announcement title" maxlength="200" />
          </div>
          <div>
            <label class="label">Body</label>
            <textarea v-model="annForm.body" rows="4" class="input" placeholder="Announcement details…"></textarea>
          </div>
          <button @click="postAnnouncement" :disabled="annLoading" class="btn-primary text-xs py-2 px-6">
            <svg v-if="annLoading" class="animate-spin" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0z" stroke-opacity="0.3"/><path d="M21 12a9 9 0 0 0-9-9"/></svg>
            Post Announcement
          </button>
        </div>
      </div>

      <p class="label mb-4">Active Announcements</p>
      <div v-if="!announcements.length" class="py-8 text-center" style="color:var(--color-text-3);font-size:0.875rem">No announcements posted.</div>
      <div v-else>
        <div class="ruled mb-0"></div>
        <div v-for="a in announcements" :key="a.id" class="py-5 border-b flex items-start justify-between gap-4" style="border-color:var(--color-border)">
          <div class="flex-1">
            <h4 style="font-family:var(--font-display);font-size:1rem;font-weight:600;color:var(--color-text)" class="mb-1">{{ a.title }}</h4>
            <p style="font-size:0.875rem;color:var(--color-text-2);line-height:1.7" class="mb-2">{{ a.body }}</p>
            <span style="font-family:var(--font-mono);font-size:0.6rem;color:var(--color-text-3)">by @{{ a.author?.username }} · {{ formatDate(a.created_at) }}</span>
          </div>
          <button @click="deleteAnnouncement(a)" class="p-1.5 flex-shrink-0 transition-opacity hover:opacity-60" style="color:var(--color-red)">
            <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><polyline points="3 6 5 6 21 6"/><path d="M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6"/></svg>
          </button>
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

    <SuspendUserModal
      :show="suspendModal.show"
      :user="suspendModal.user"
      @confirm="handleSuspendConfirm"
      @cancel="handleSuspendCancel"
    />

    <!-- ── User Detail Modal ─────────────────────────────────────────────── -->
    <Transition name="page-fade">
      <div
        v-if="selectedUser"
        class="fixed inset-0 z-50 flex items-center justify-center p-4"
        style="background:rgba(0,0,0,0.6);backdrop-filter:blur(4px)"
        @click.self="closeUserDetail"
      >
        <div class="w-full max-w-lg" style="background:var(--color-surface);border:1px solid var(--color-border);border-radius:2px">

          <!-- Modal header -->
          <div class="flex items-center justify-between px-6 py-4 border-b" style="border-color:var(--color-border)">
            <div class="flex items-center gap-3">
              <div class="w-9 h-9 flex items-center justify-center text-sm font-bold flex-shrink-0" style="background:var(--color-amber);color:var(--color-on-amber);font-family:var(--font-mono);border-radius:1px">
                {{ (selectedUser.username || 'U')[0].toUpperCase() }}
              </div>
              <div>
                <div class="flex items-center gap-2 flex-wrap">
                  <span style="font-family:var(--font-display);font-size:1.1rem;font-weight:700;color:var(--color-text)">{{ selectedUser.username }}</span>
                  <span v-for="r in selectedUser.roles" :key="r" class="badge text-[10px]" :style="roleColor(r)">{{ r }}</span>
                  <span v-if="selectedUser.is_suspended" class="badge text-[10px]" style="background:rgba(192,82,69,0.15);color:var(--color-red)">suspended</span>
                  <span v-if="!selectedUser.active" class="badge text-[10px]" style="background:rgba(192,82,69,0.1);color:var(--color-text-3)">inactive</span>
                </div>
                <p style="font-family:var(--font-mono);font-size:0.6rem;color:var(--color-text-3)">ID #{{ selectedUser.id }}</p>
              </div>
            </div>
            <button @click="closeUserDetail" class="p-1.5 transition-opacity hover:opacity-60" style="color:var(--color-text-3)">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round">
                <line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>
              </svg>
            </button>
          </div>

          <!-- Details grid -->
          <div class="px-6 py-5 space-y-4">
            <!-- Row: email -->
            <div class="grid grid-cols-[120px_1fr] gap-2 items-start">
              <span class="label" style="margin:0;padding-top:1px">Email</span>
              <span style="font-size:0.875rem;color:var(--color-text);font-family:var(--font-mono);font-size:0.75rem">{{ selectedUser.email }}</span>
            </div>
            <!-- Row: bio -->
            <div v-if="selectedUser.bio" class="grid grid-cols-[120px_1fr] gap-2 items-start">
              <span class="label" style="margin:0;padding-top:1px">Bio</span>
              <span style="font-size:0.875rem;color:var(--color-text-2);line-height:1.6">{{ selectedUser.bio }}</span>
            </div>
            <!-- Row: joined -->
            <div class="grid grid-cols-[120px_1fr] gap-2 items-center">
              <span class="label" style="margin:0">Joined</span>
              <span style="font-family:var(--font-mono);font-size:0.72rem;color:var(--color-text-2)">{{ formatDate(selectedUser.created_at) }}</span>
            </div>
            <!-- Row: last login -->
            <div class="grid grid-cols-[120px_1fr] gap-2 items-center">
              <span class="label" style="margin:0">Last Login</span>
              <span style="font-family:var(--font-mono);font-size:0.72rem;color:var(--color-text-2)">{{ formatDate(selectedUser.last_login_at) }}</span>
            </div>
            <!-- Row: projects -->
            <div class="grid grid-cols-[120px_1fr] gap-2 items-center">
              <span class="label" style="margin:0">Projects</span>
              <span style="font-family:var(--font-mono);font-size:0.72rem;color:var(--color-text-2)">{{ selectedUser.project_count }}</span>
            </div>
            <!-- Row: account status -->
            <div class="grid grid-cols-[120px_1fr] gap-2 items-center">
              <span class="label" style="margin:0">Status</span>
              <span style="font-family:var(--font-mono);font-size:0.72rem" :style="selectedUser.is_suspended ? 'color:var(--color-red)' : 'color:var(--color-green)'">
                {{ selectedUser.is_suspended ? 'Suspended' : 'Active' }}
              </span>
            </div>
            <!-- Suspension info -->
            <div v-if="selectedUser.is_suspended" class="px-4 py-3 border-l-2" style="border-color:var(--color-red);background:rgba(192,82,69,0.06);border-radius:1px">
              <p class="label" style="margin-bottom:0.25rem">Suspension Reason</p>
              <p style="font-size:0.8125rem;color:var(--color-red)">{{ selectedUser.suspended_reason || 'No reason provided.' }}</p>
              <p style="font-family:var(--font-mono);font-size:0.6rem;color:var(--color-text-3);margin-top:0.25rem">Since {{ formatDate(selectedUser.suspended_at) }}</p>
            </div>
          </div>

          <!-- Actions footer -->
          <div v-if="!selectedUser.roles.includes('admin')" class="px-6 py-4 border-t flex items-center gap-2 flex-wrap" style="border-color:var(--color-border);background:var(--color-surface-2)">
            <!-- Role toggle -->
            <button
              v-if="!selectedUser.roles.includes('moderator')"
              @click="setRoleModal(selectedUser, 'moderator')"
              class="px-3 py-1.5 text-xs border transition-all"
              style="border-radius:1px;font-family:var(--font-mono);border-color:var(--color-blue);color:var(--color-blue)"
            >+ Moderator</button>
            <button
              v-else
              @click="setRoleModal(selectedUser, 'user')"
              class="px-3 py-1.5 text-xs border transition-all"
              style="border-radius:1px;font-family:var(--font-mono);border-color:var(--color-border);color:var(--color-text-3)"
            >− Remove Mod</button>
            <!-- Suspend / Activate -->
            <button
              v-if="!selectedUser.is_suspended"
              @click="suspendUserModal(selectedUser)"
              class="btn-danger text-xs py-1.5 px-4"
            >Suspend</button>
            <button
              v-else
              @click="activateUserModal(selectedUser)"
              class="btn-ghost-green text-xs py-1.5 px-4"
            >Activate</button>
            <!-- spacer -->
            <div class="flex-1"></div>
            <!-- Delete -->
            <button @click="deleteUserModal(selectedUser)" class="btn-danger text-xs py-1.5 px-4">
              <svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><polyline points="3 6 5 6 21 6"/><path d="M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6"/></svg>
              Delete User
            </button>
          </div>
          <div v-else class="px-6 py-3 border-t" style="border-color:var(--color-border);background:var(--color-surface-2)">
            <p style="font-family:var(--font-mono);font-size:0.6rem;color:var(--color-text-3)">Admin accounts cannot be modified.</p>
          </div>

        </div>
      </div>
    </Transition>
  </div>
</template>
