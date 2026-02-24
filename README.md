# DevLog

> **Build in public.** A platform for developers to document projects, share progress logs, and get community feedback.

DevLog bridges the gap between a private coding journal and a polished portfolio — helping developers track progress, prove their work, and simplify documentation one log entry at a time.

---

## Features

- **JWT Authentication** — Secure sign-up, login, and session management
- **Project CRUD** — Create, browse, update, and delete projects with tech stack tags
- **Log Entries** — Append timestamped progress updates with mood tracking
- **Comments** — Community feedback on individual log entries
- **Stars** — Bookmark projects you find interesting
- **Admin Panel** — User management, role assignment, suspension, announcements
- **Moderation Queue** — Staff tools to hide/restore/delete logs and comments
- **Explore Feed** — Browse public projects filtered by tech, status, or keyword

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Flask, Flask-SQLAlchemy, Flask-Security-Too, Flask-CORS |
| Frontend | Vue 3 (Composition API), Pinia, Tailwind CSS v4, Vite |
| Database | SQLite (dev) · PostgreSQL (prod) |
| Auth | JWT via Flask-Security-Too |
| Fonts | Fraunces · JetBrains Mono · DM Sans |

---

## Project Structure

```
devlog/
├── backend/
│   ├── app/
│   │   ├── __init__.py       # App factory
│   │   ├── models.py         # SQLAlchemy models
│   │   ├── extensions.py     # Flask extensions
│   │   ├── utils.py          # Helpers & decorators
│   │   └── routes/
│   │       ├── auth.py       # Register, login, me
│   │       ├── projects.py   # Project CRUD + star
│   │       ├── logs.py       # Log entry CRUD
│   │       ├── comments.py   # Comment CRUD
│   │       ├── users.py      # Public user profiles
│   │       ├── admin.py      # Admin-only endpoints
│   │       └── moderation.py # Mod queue endpoints
│   ├── config.py
│   ├── run.py
│   └── requirements.txt
└── frontend/
    └── src/
        ├── api/axios.js      # Axios + JWT interceptor
        ├── stores/auth.js    # Pinia auth store
        ├── router/index.js   # Vue Router + guards
        ├── components/       # Navbar, ProjectCard, LogEntry, …
        └── views/            # All page views
```

---

## Getting Started

### Prerequisites

- Python 3.11+
- Node.js 20.19+ or 22.12+
- [uv](https://github.com/astral-sh/uv) (recommended) or pip

### Backend

```bash
cd backend

# Install dependencies (uv)
uv sync

# Copy and configure environment
cp .env.example .env
# Edit .env — set SECRET_KEY, ADMIN_EMAIL, ADMIN_PASSWORD, etc.

# Run the dev server (auto-creates DB and seeds admin on first boot)
uv run run.py
```

The API will be available at `http://localhost:5000/api`.

### Frontend

```bash
cd frontend

npm install
npm run dev
```

The app will be available at `http://localhost:5173`.

> Vite proxies `/api` requests to `http://localhost:5000` automatically — no CORS config needed in dev.

---

## Environment Variables

| Variable | Description |
|---|---|
| `FLASK_ENV` | `development` or `production` |
| `SECRET_KEY` | Flask secret key — **change in production** |
| `SECURITY_PASSWORD_SALT` | bcrypt salt — **change in production** |
| `ADMIN_EMAIL` | Auto-seeded admin account email |
| `ADMIN_USERNAME` | Auto-seeded admin account username |
| `ADMIN_PASSWORD` | Auto-seeded admin account password |
| `DATABASE_URL` | PostgreSQL URL (leave blank to use SQLite) |

---

## License

MIT — see [LICENSE](LICENSE).

---

## Contributing

1. Fork the repository and create a feature branch (`git checkout -b feat/your-feature`).
2. Make your changes, following the existing code style.
3. Test both backend and frontend before opening a PR.
4. Open a pull request with a clear description of the change and why it's needed.

Bug reports and feature requests are welcome via [Issues](../../issues).
