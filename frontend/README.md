# DevLog — Frontend

The Vue 3 client for [DevLog](../README.md) — a platform for developers to document projects, share progress logs, and get community feedback.

---

## Tech Stack

| Tool | Version | Purpose |
|---|---|---|
| [Vue 3](https://vuejs.org/) | ^3.5 | UI framework (Composition API + `<script setup>`) |
| [Vite](https://vite.dev/) | ^7.3 | Dev server and bundler |
| [Pinia](https://pinia.vuejs.org/) | ^3.0 | Global state management |
| [Vue Router](https://router.vuejs.org/) | ^5.0 | Client-side routing with navigation guards |
| [Tailwind CSS](https://tailwindcss.com/) | ^4.2 | Utility-first CSS (via `@tailwindcss/vite` plugin) |
| [Axios](https://axios-http.com/) | ^1.13 | HTTP client with JWT interceptor |
| [VueUse](https://vueuse.org/) | ^14.2 | Composition utility helpers |

---

## Project Structure

```
frontend/
├── index.html
├── vite.config.js
├── jsconfig.json
├── package.json
└── src/
    ├── main.js               # App entry point
    ├── App.vue               # Root component
    ├── api/
    │   └── axios.js          # Axios instance + JWT auth interceptor
    ├── assets/
    │   └── main.css          # Tailwind base styles + custom fonts
    ├── components/
    │   ├── CommentItem.vue   # Individual comment with reply/delete actions
    │   ├── ConfirmModal.vue  # Reusable confirmation dialog
    │   ├── LogEntry.vue      # Log card with mood, date, and actions
    │   ├── Navbar.vue        # Top navigation bar
    │   └── ProjectCard.vue   # Project summary card for feeds
    ├── router/
    │   └── index.js          # Route definitions + auth/role guards
    ├── stores/
    │   ├── auth.js           # User session, login, logout (Pinia)
    │   └── theme.js          # Light/dark theme preference (Pinia)
    └── views/
        ├── HomeView.vue          # Landing page
        ├── LoginView.vue         # Login form
        ├── RegisterView.vue      # Registration form
        ├── DashboardView.vue     # Authenticated user's projects + logs
        ├── ExploreView.vue       # Public feed with search and filters
        ├── ProjectDetailView.vue # Single project with log timeline
        ├── CreateProjectView.vue # New project form
        ├── EditProjectView.vue   # Edit existing project
        ├── AdminDashboardView.vue # Admin — user management & announcements
        └── ModDashboardView.vue  # Mod queue — hide/restore/delete content
```

---

## Setup

**Requirements:** Node.js `^20.19.0` or `>=22.12.0`

```sh
# Install dependencies
npm install

# Start development server (hot-reload)
npm run dev
```

The app will be available at `http://localhost:5173`.

> API calls to `/api/*` are proxied to `http://localhost:5000` by Vite — no manual CORS configuration needed during development. Make sure the backend is running.

---

## Available Scripts

| Script | Description |
|---|---|
| `npm run dev` | Start dev server with HMR at `http://localhost:5173` |
| `npm run build` | Compile and minify for production into `dist/` |
| `npm run preview` | Locally preview the production build |

---

## Routes

| Path | View | Auth Required |
|---|---|---|
| `/` | `HomeView` | No |
| `/login` | `LoginView` | No (redirects if logged in) |
| `/register` | `RegisterView` | No (redirects if logged in) |
| `/dashboard` | `DashboardView` | Yes |
| `/explore` | `ExploreView` | No |
| `/projects/:id` | `ProjectDetailView` | No |
| `/projects/new` | `CreateProjectView` | Yes |
| `/projects/:id/edit` | `EditProjectView` | Yes (owner only) |
| `/admin` | `AdminDashboardView` | Yes (admin role) |
| `/mod` | `ModDashboardView` | Yes (mod+ role) |

---

## Recommended IDE Setup

[VS Code](https://code.visualstudio.com/) + [Vue (Official)](https://marketplace.visualstudio.com/items?itemName=Vue.volar) extension.

### Browser DevTools

- Chrome / Edge / Brave: [Vue.js devtools](https://chromewebstore.google.com/detail/vuejs-devtools/nhdogjmejiglipccpnnnanhbledajbpd)
- Firefox: [Vue.js devtools](https://addons.mozilla.org/en-US/firefox/addon/vue-js-devtools/)
