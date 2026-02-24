<script setup>
import { ref, watch } from 'vue'

const props = defineProps({
  show: { type: Boolean, default: false },
  log:  { type: Object,  default: null  },
})
const emit = defineEmits(['confirm', 'cancel'])

const reason = ref('Violates community guidelines.')

// Reset reason each time the modal opens
watch(() => props.show, (val) => {
  if (val) reason.value = 'Violates community guidelines.'
})

function submit() {
  const trimmed = reason.value.trim()
  if (!trimmed) return
  emit('confirm', trimmed)
}
</script>

<template>
  <Teleport to="body">
    <Transition name="modal">
      <div
        v-if="show"
        class="modal-overlay"
        @mousedown.self="emit('cancel')"
      >
        <div class="modal-box" role="dialog" aria-modal="true" aria-labelledby="hide-modal-title">

          <!-- Icon -->
          <div class="modal-icon">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none"
              stroke="var(--color-amber, #d97706)" stroke-width="2"
              stroke-linecap="round" stroke-linejoin="round">
              <path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94"/>
              <path d="M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19"/>
              <line x1="1" y1="1" x2="23" y2="23"/>
            </svg>
          </div>

          <!-- Title -->
          <h3 id="hide-modal-title" class="modal-title">Hide Log Entry</h3>

          <!-- Log preview -->
          <p v-if="log?.title" class="modal-log-name">
            "{{ log.title || 'Untitled entry' }}"
          </p>

          <p class="modal-message">
            This entry will be hidden from public view. The project owner will be shown the reason below.
          </p>

          <!-- Reason input -->
          <div class="modal-field">
            <label for="hide-reason" class="modal-label">Reason</label>
            <textarea
              id="hide-reason"
              v-model="reason"
              class="modal-textarea"
              rows="3"
              placeholder="e.g. Violates community guidelines."
              @keydown.enter.ctrl="submit"
            ></textarea>
            <span class="modal-hint">Ctrl + Enter to confirm</span>
          </div>

          <!-- Actions -->
          <div class="modal-actions">
            <button class="btn-ghost py-2 px-5 text-sm" @click="emit('cancel')">Cancel</button>
            <button
              class="btn-hide py-2 px-5 text-sm"
              :disabled="!reason.trim()"
              @click="submit"
            >Hide Entry</button>
          </div>

        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<style scoped>
.modal-overlay {
  position: fixed;
  inset: 0;
  z-index: 9999;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 1rem;
  background: rgba(0, 0, 0, 0.55);
  backdrop-filter: blur(4px);
}

.modal-box {
  width: 100%;
  max-width: 420px;
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: 10px;
  padding: 2rem 1.75rem 1.5rem;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.5rem;
  box-shadow: 0 24px 60px rgba(0, 0, 0, 0.5);
}

.modal-icon {
  width: 48px;
  height: 48px;
  border-radius: 50%;
  background: rgba(217, 119, 6, 0.12);
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 0.25rem;
}

.modal-title {
  font-family: var(--font-display);
  font-size: 1.125rem;
  font-weight: 700;
  color: var(--color-text);
  text-align: center;
  margin: 0;
}

.modal-log-name {
  font-family: var(--font-mono);
  font-size: 0.7rem;
  color: var(--color-text-3);
  text-align: center;
  margin: 0;
  max-width: 100%;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.modal-message {
  font-size: 0.8125rem;
  color: var(--color-text-2);
  text-align: center;
  line-height: 1.55;
  margin: 0.25rem 0 0.25rem;
}

.modal-field {
  width: 100%;
  display: flex;
  flex-direction: column;
  gap: 0.35rem;
  margin-top: 0.25rem;
}

.modal-label {
  font-family: var(--font-mono);
  font-size: 0.6rem;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  color: var(--color-text-3);
}

.modal-textarea {
  width: 100%;
  background: var(--color-surface-2, var(--color-bg));
  border: 1px solid var(--color-border);
  border-radius: 6px;
  padding: 0.6rem 0.75rem;
  font-size: 0.8125rem;
  color: var(--color-text);
  font-family: var(--font-sans, inherit);
  line-height: 1.55;
  resize: vertical;
  min-height: 72px;
  transition: border-color 0.15s;
  outline: none;
}
.modal-textarea:focus {
  border-color: var(--color-amber, #d97706);
}

.modal-hint {
  font-family: var(--font-mono);
  font-size: 0.575rem;
  color: var(--color-text-3);
  align-self: flex-end;
}

.modal-actions {
  display: flex;
  gap: 0.75rem;
  margin-top: 0.75rem;
  width: 100%;
  justify-content: center;
}

.btn-hide {
  background: rgba(217, 119, 6, 0.15);
  color: var(--color-amber, #d97706);
  border: 1px solid rgba(217, 119, 6, 0.4);
  border-radius: 6px;
  font-family: var(--font-mono);
  font-size: 0.7rem;
  letter-spacing: 0.05em;
  cursor: pointer;
  transition: background 0.15s, border-color 0.15s;
}
.btn-hide:hover:not(:disabled) {
  background: rgba(217, 119, 6, 0.25);
  border-color: rgba(217, 119, 6, 0.7);
}
.btn-hide:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

/* Transition */
.modal-enter-active,
.modal-leave-active {
  transition: opacity 0.18s ease;
}
.modal-enter-active .modal-box,
.modal-leave-active .modal-box {
  transition: transform 0.18s ease, opacity 0.18s ease;
}
.modal-enter-from,
.modal-leave-to {
  opacity: 0;
}
.modal-enter-from .modal-box,
.modal-leave-to .modal-box {
  transform: scale(0.95) translateY(8px);
  opacity: 0;
}
</style>
