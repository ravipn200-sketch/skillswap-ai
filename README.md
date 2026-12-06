# SkillSwap AI

**SkillSwap AI** is a universal learning platform where users can learn any skill, teach skills, exchange knowledge, enroll in courses, connect with mentors, and receive personalized AI learning assistance.

---

## Project Structure

```text
skillswap-ai/
├── frontend/
│   ├── src/
│   │   ├── assets/          # Custom illustrations and visual media
│   │   ├── components/      # Reusable UI, navigation, and state-feedback components
│   │   ├── context/         # Global React contexts (AuthContext)
│   │   ├── hooks/           # Custom hooks (useAuth, useHealthCheck)
│   │   ├── layouts/         # Shared page layouts (MainLayout)
│   │   ├── pages/           # Route-level pages (Home, Login, Register, Dashboard)
│   │   ├── services/        # Axios client and API service modules
│   │   ├── styles/          # Centralized CSS design tokens and global styles
│   │   ├── utils/           # Client-side utility helpers (token storage)
│   │   ├── App.jsx          # Router and provider composition
│   │   └── main.jsx         # Application entry point
│   ├── .env.example
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
├── backend/
│   ├── app/
│   │   ├── core/            # Config, MongoDB lifecycle, JWT security, exception handlers
│   │   ├── models/          # MongoDB document builders and serializers
│   │   ├── routes/          # Versioned API routers (/api/v1/health, /api/v1/auth)
│   │   ├── schemas/         # Pydantic request and response schemas
│   │   ├── services/        # Business logic layer (auth_service)
│   │   ├── utils/           # Shared backend response helpers
│   │   └── main.py          # FastAPI application factory and lifespan
│   ├── .env.example
│   └── requirements.txt
└── README.md
```

---

## Design System

- **Background:** `#F5F0E8`
- **Primary:** `#173F3A`
- **Secondary:** `#E9A58D`
- **Accent:** `#D9E8C5`
- **White:** `#FFFFFF`
- **Text:** `#242B28`

---

## Running Locally

### Prerequisites
- **Node.js** 18+ and **npm**
- **Python** 3.11+
- **MongoDB** (local instance on `mongodb://localhost:27017` or a MongoDB Atlas connection string)

### 1. Start the Backend (FastAPI)

```powershell
cd skillswap-ai\backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

- API Root: `http://localhost:8000/`
- Health Check: `http://localhost:8000/api/v1/health`
- Interactive Docs: `http://localhost:8000/docs`

### 2. Start the Frontend (React + Vite)

```powershell
cd skillswap-ai\frontend
npm install
Copy-Item .env.example .env
npm run dev
```

- Frontend App: `http://localhost:5173`
