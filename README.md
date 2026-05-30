# Enterprise RAG Intelligence System

A production-grade, secure, context-aware Retrieval-Augmented Generation (RAG) system with strict Role-Based Access Control (RBAC) for enterprise data.

## Architecture

```
Next.js Frontend → FastAPI Backend → LangChain Orchestrator → Query Router
                                                                    ↓
                                                            Hybrid Retriever
                                                           ↙              ↘
                                                    ChromaDB            Keyword Search
                                                         ↓              ↓
                                                    Re-ranker + RBAC Filter
                                                              ↓
                                                    Gemini 1.5 Flash LLM
                                                              ↓
                                                    Cited Secure Response
```

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Next.js 14, Tailwind CSS |
| Backend | Python FastAPI |
| AI/RAG | LangChain, Google Gemini, sentence-transformers |
| Vector DB | ChromaDB (persistent, local) |
| Database | SQLite (via SQLAlchemy) |
| Auth | JWT + bcrypt |

## Quick Start

### Prerequisites
- Python 3.10+
- Node.js 18+
- (Optional) Google Gemini API key for AI responses

### 1. Backend Setup

```bash
cd backend
python -m venv venv
venv\Scripts\activate   # Windows
pip install -r requirements.txt
```

Create `.env` file:
```
GEMINI_API_KEY=your-key-here
JWT_SECRET_KEY=your-secret
DATASETS_DIR=../datasets
```

Start the backend:
```bash
uvicorn main:app --reload --port 8000
```

### 2. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

### 3. Initial Data Ingestion

1. Login as `admin` / `password123`
2. Go to Admin Dashboard → Overview
3. Click "Ingest All Datasets"

## Demo Accounts

| Username | Role | Department | Access |
|----------|------|------------|--------|
| admin | Admin | Admin | Full access |
| sarah.johnson | HR | HR | Employee docs, handbook |
| michael.chen | Engineering | Engineering | Tech docs, alerts, deployments |
| emily.rodriguez | Finance | Finance | Invoices, financial reports |
| robert.garcia | Compliance | Compliance | Audit trails, compliance reports |

Password for all: `password123`

## RBAC Access Matrix

| Department | HR Docs | Finance Docs | Engineering Docs | Compliance Docs | General |
|------------|---------|-------------|-----------------|----------------|---------|
| Admin | ✅ | ✅ | ✅ | ✅ | ✅ |
| HR | ✅ | ❌ | ❌ | ❌ | ✅ |
| Finance | Salary only | ✅ | ❌ | ❌ | ✅ |
| Engineering | ❌ | ❌ | ✅ | ❌ | ✅ |
| Compliance | ❌ | ❌ | ❌ | ✅ | ✅ |

## Features

### Chat Interface
- Natural language queries
- Source citations with expandable details
- Confidence score indicators
- Role-aware example queries
- Real-time typing indicators

### Admin Dashboard
- System statistics overview
- Document management & ingestion
- User role management
- Audit log viewer

### Security
- JWT authentication
- RBAC pre-retrieval filtering
- Document-level access control
- Audit logging for all actions
- Access denial for unauthorized queries

### RAG Pipeline
- Keyword-based query routing
- ChromaDB vector similarity search
- Keyword-boosted re-ranking
- Confidence scoring
- Source citation extraction
- Gemini LLM generation (with fallback)

## Project Structure

```
enterprise-rag/
├── frontend/          # Next.js application
│   ├── app/           # Pages (login, chat, admin)
│   └── lib/           # API client
├── backend/           # FastAPI application
│   ├── api/           # Route handlers
│   ├── auth/          # JWT & RBAC
│   ├── rag/           # RAG pipeline
│   ├── ingestion/     # Data loaders
│   ├── vectorstore/   # ChromaDB
│   ├── db/            # SQLAlchemy models
│   └── utils/         # Logging
├── datasets/          # Synthetic enterprise data
│   ├── pdfs/          # Document files
│   ├── csv/           # Structured data
│   ├── json/          # Logs & alerts
│   └── sql/           # Schema & seeds
└── docker/            # Docker configs
```

## API Endpoints

### Auth
- `POST /api/auth/login` - JWT login
- `POST /api/auth/register` - User registration
- `GET /api/auth/me` - Current user profile

### Chat
- `POST /api/chat/query` - RAG query (authenticated + RBAC)
- `GET /api/chat/history` - Chat history

### Admin
- `GET /api/admin/users` - List users
- `PUT /api/admin/users/{id}/role` - Update role
- `GET /api/admin/audit-logs` - Audit trail
- `GET /api/admin/documents` - Document list
- `GET /api/admin/stats` - System statistics

### Documents
- `POST /api/documents/upload` - Upload document
- `POST /api/documents/ingest-all` - Bulk ingestion
- `DELETE /api/documents/{id}` - Delete document
