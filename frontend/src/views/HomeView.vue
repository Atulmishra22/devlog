<script setup>
import { RouterLink } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()

const features = [
  { num: '01', title: 'Structured Logs', desc: 'Write daily entries for each project. Track progress, blockers, discoveries — in one place, not scattered across tabs.' },
  { num: '02', title: 'Public or Private', desc: "Choose what the world sees. Publish your journey to build reputation, or keep drafts private until you\'re ready." },
  { num: '03', title: 'Community Signal', desc: 'Stars and comments from other builders. Real feedback from people in the trenches — not a like counter.' },
]
</script>

<template>
  <div>
    <section class="max-w-5xl mx-auto px-5 sm:px-8 pt-20 pb-24">
      <div class="grid lg:grid-cols-2 gap-16 items-center">
        <div>
          <div class="flex items-center gap-3 mb-8">
            <div class="w-1.5 h-1.5 rounded-full" style="background:var(--color-amber)"></div>
            <span style="font-family:var(--font-mono);font-size:0.65rem;letter-spacing:0.15em;color:var(--color-amber);text-transform:uppercase;font-weight:600">Developer Journal</span>
          </div>
          <h1 style="font-family:var(--font-display);font-size:clamp(2.5rem,5vw,4rem);line-height:1.05;font-weight:700;color:var(--color-text)">
            Your work<br>
            <span style="font-style:italic;color:var(--color-amber)">deserves</span><br>
            a record.
          </h1>
          <p class="mt-6 text-lg leading-relaxed" style="color:var(--color-text-2);max-width:38ch">
            DevLog is where builders document the work. Log entries, not updates. A journal, not a dashboard.
          </p>
          <div class="flex items-center gap-4 mt-10">
            <RouterLink v-if="!auth.isAuthenticated" to="/register" class="btn-primary py-3 px-7 text-sm">Start your log</RouterLink>
            <RouterLink v-else to="/dashboard" class="btn-primary py-3 px-7 text-sm">Open Dashboard</RouterLink>
            <RouterLink to="/explore" class="btn-ghost py-3 px-7 text-sm">Browse projects</RouterLink>
          </div>
        </div>

        <div class="hidden lg:block">
          <div class="border" style="border-color:var(--color-border);border-radius:2px;background:var(--color-surface)">
            <div class="flex items-center gap-1.5 px-4 py-3 border-b" style="border-color:var(--color-border);background:var(--color-surface-2)">
              <div class="w-2.5 h-2.5 rounded-full" style="background:var(--color-red);opacity:0.7"></div>
              <div class="w-2.5 h-2.5 rounded-full" style="background:var(--color-amber);opacity:0.7"></div>
              <div class="w-2.5 h-2.5 rounded-full" style="background:var(--color-green);opacity:0.7"></div>
              <span class="ml-3" style="font-family:var(--font-mono);font-size:0.6rem;color:var(--color-text-3);letter-spacing:0.08em">devlog / my-portfolio / log</span>
            </div>
            <div class="px-5 py-5 space-y-5">
              <div>
                <div class="flex items-baseline justify-between mb-1.5">
                  <span style="font-family:var(--font-display);font-size:0.9rem;font-weight:600;color:var(--color-text)">Finally got the animation working</span>
                  <span style="font-family:var(--font-mono);font-size:0.6rem;color:var(--color-text-3)">Jan 12</span>
                </div>
                <p style="font-size:0.8125rem;line-height:1.65;color:var(--color-text-2)">Spent 3 hours on this. Turns out the issue was requestAnimationFrame before the DOM paint. Added a double-rAF and it works.</p>
                <div class="flex items-center gap-2 mt-3">
                  <span class="badge">Vue 3</span>
                  <span class="badge">CSS</span>
                  <span style="font-family:var(--font-mono);font-size:0.6rem;color:var(--color-green)">⚡ productive</span>
                </div>
              </div>
              <div class="border-t pt-4 space-y-1" style="border-color:var(--color-border-2)">
                <div class="flex items-baseline justify-between">
                  <span style="font-family:var(--font-display);font-size:0.85rem;font-style:italic;color:var(--color-text-2)">Refactoring the state management…</span>
                  <span style="font-family:var(--font-mono);font-size:0.6rem;color:var(--color-text-3)">Jan 10</span>
                </div>
              </div>
              <div class="border-t pt-4" style="border-color:var(--color-border-2)">
                <div class="flex items-baseline justify-between">
                  <span style="font-family:var(--font-display);font-size:0.85rem;font-style:italic;color:var(--color-text-2)">Set up CI pipeline for the first time</span>
                  <span style="font-family:var(--font-mono);font-size:0.6rem;color:var(--color-text-3)">Jan 8</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <div class="max-w-5xl mx-auto px-5 sm:px-8"><div class="ruled"></div></div>

    <section class="max-w-5xl mx-auto px-5 sm:px-8 py-20">
      <div class="flex items-center gap-4 mb-12">
        <h2 style="font-family:var(--font-display);font-size:1.75rem;font-weight:700;color:var(--color-text)">What DevLog is for</h2>
        <div class="flex-1 h-px" style="background:var(--color-border)"></div>
      </div>
      <div class="space-y-0">
        <div
          v-for="f in features"
          :key="f.num"
          class="flex gap-8 py-8 border-b group transition-colors"
          style="border-color:var(--color-border)"
        >
          <div style="font-family:var(--font-mono);font-size:0.75rem;color:var(--color-amber);font-weight:700;min-width:2.5rem;padding-top:0.125rem">{{ f.num }}</div>
          <div class="flex-1">
            <h3 style="font-family:var(--font-display);font-size:1.1rem;font-weight:600;color:var(--color-text)" class="mb-2">{{ f.title }}</h3>
            <p style="font-size:0.875rem;line-height:1.75;color:var(--color-text-2);max-width:55ch">{{ f.desc }}</p>
          </div>
        </div>
      </div>
    </section>

    <section class="border-t" style="border-color:var(--color-border);background:var(--color-surface)">
      <div class="max-w-5xl mx-auto px-5 sm:px-8 py-20 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-8">
        <div>
          <h2 style="font-family:var(--font-display);font-size:2rem;font-weight:700;color:var(--color-text);font-style:italic">Ready to start logging?</h2>
          <p class="mt-2" style="color:var(--color-text-2);font-size:0.9375rem">Open a project. Write your first entry. Ship in public.</p>
        </div>
        <RouterLink v-if="!auth.isAuthenticated" to="/register" class="btn-primary py-3 px-8 text-sm whitespace-nowrap">Create free account</RouterLink>
        <RouterLink v-else to="/projects/create" class="btn-primary py-3 px-8 text-sm whitespace-nowrap">Create a project</RouterLink>
      </div>
    </section>
  </div>
</template>
