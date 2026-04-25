# 🔍 AI Search Engine - Hybrid RAG + Web Search

A production-ready AI search engine that combines **local document retrieval (RAG)** with **live web search** to provide comprehensive, cited answers on any topic.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115.6-009688.svg)](https://fastapi.tiangolo.com/)
[![Next.js](https://img.shields.io/badge/Next.js-14-000000.svg)](https://nextjs.org/)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED.svg)](https://www.docker.com/)

## ✨ Features

### 🎯 Hybrid Search
- **Document RAG**: Upload PDFs/TXT files, embed with sentence-transformers, retrieve with FAISS
- **Web Search**: Live search via DuckDuckGo for current information
- **Intelligent Routing**: Prioritizes uploaded documents, supplements with web results
- **No API Keys Required**: Works offline with documents, graceful fallback for web search

### 🚀 Tech Stack
| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Frontend** | Next.js 14 + TypeScript + Tailwind CSS | Modern responsive UI |
| **Backend** | FastAPI + Uvicorn | High-performance REST API |
| **Vector DB** | FAISS + sentence-transformers | Semantic document search |
| **SQL DB** | PostgreSQL 16 | Document metadata & chunks |
| **Cache** | Redis 7 | Query result caching |
| **Search** | DuckDuckGo API | Web search integration |
| **LLM** | OpenAI API (optional) | Answer generation |
| **Container** | Docker + Docker Compose | Reproducible deployment |

### 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Next.js Frontend (3001)                  │
│         Chat UI + Document Upload + Web Search               │
└──────────────────────┬──────────────────────────────────────┘
                       │ HTTP/REST
┌──────────────────────▼──────────────────────────────────────┐
│                   FastAPI Backend (8000)                    │
├─────────────────────────────────────────────────────────────┤
│  ┌──────────────┐      ┌──────────────┐    ┌────────────┐   │
│  │  Hybrid      │─────▶│ PostgreSQL   │    │   Redis    │   │
│  │  Search      │      │  (Metadata)  │    │  (Cache)   │   │
│  └──────────────┘      └──────────────┘    └────────────┘   │
│       │          │
│       ▼          ▼
│    FAISS      DuckDuckGo
│  (Vectors)    (Web Search)
└─────────────────────────────────────────────────────────────┘
```

### 📁 Project Structure

```
ai-search-engine/
├── backend/
│   ├── app/
│   │   ├── core/              # Config & settings
│   │   ├── db/                # Database models & session
│   │   ├── schemas/           # Pydantic models
│   │   ├── services/
│   │   │   ├── hybrid_search.py    # RAG + Web search
│   │   │   ├── ingest_service.py   # Document upload
│   │   │   ├── embedding.py        # Vector generation
│   │   │   ├── vector_store.py     # FAISS wrapper
│   │   │   └── ...
│   │   └── main.py           # FastAPI app
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── app/
│   │   ├── layout.tsx         # Root layout
│   │   └── page.tsx           # Home page
│   ├── components/
│   │   └── Chat.tsx           # Main UI component
│   ├── lib/
│   │   └── api.ts             # API client
│   ├── package.json
│   ├── tailwind.config.ts
│   └── Dockerfile
├── docker-compose.yml         # Multi-container orchestration
└── README.md
```

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose
- (Optional) OpenAI API key for AI answer generation

### 1️⃣ Clone & Configure

```bash
git clone https://github.com/yourusername/ai-search-engine.git
cd ai-search-engine
cp .env.example .env
```

### 2️⃣ Update `.env` (Optional)

```env
# Leave empty to work without AI answer generation
OPENAI_API_KEY=sk-proj-your-key-here
OPENAI_MODEL=gpt-4-mini

# Database (auto-configured for Docker)
DATABASE_URL=postgresql+psycopg2://postgres:postgres@postgres:5434/aisearch
REDIS_URL=redis://redis:6381/0

# CORS origins
ALLOWED_ORIGINS=http://localhost:3001,http://frontend:3000
```

### 3️⃣ Start Services

```bash
docker compose up --build
```

**Access:**
- 🌐 Frontend: http://localhost:3001
- 🔌 API Docs: http://localhost:8001/docs
- 📊 API Health: http://localhost:8001/health

## 💡 Usage

### Search the Web
1. Type a question: *"What is Rust programming?"*
2. Get instant web results with AI summary (no documents needed)
3. Click sources to visit websites

### Upload & Search Documents
1. Click **"Upload Docs"** button
2. Select PDFs/TXT files
3. Ask questions about your documents
4. Get answers with cited chunks
5. Results auto-supplement with web search if needed

### API Examples

#### Search (Web + Documents)
```bash
curl -X POST http://localhost:8001/search \
  -H "Content-Type: application/json" \
  -d '{"query": "How to use Docker?", "top_k": 5}'
```

Response:
```json
{
  "query": "How to use Docker?",
  "answer": "Docker is a containerization platform that packages applications with dependencies...",
  "sources": [
    {
      "title": "Docker Getting Started",
      "snippet": "Docker containers wrap up software...",
      "url": "https://docs.docker.com/...",
      "type": "web"
    }
  ],
  "source_type": "web",
  "cached": false
}
```

#### Upload Documents
```bash
curl -X POST http://localhost:8001/ingest \
  -F "files=@document.pdf" \
  -F "files=@guide.txt"
```

#### List Documents
```bash
curl http://localhost:8001/documents
```

## 📦 Deployment

### Docker (Recommended)
Already set up! Just run:
```bash
docker compose up -d
```

### Manual Backend (Linux/macOS)

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### Manual Frontend (Linux/macOS)

```bash
cd frontend
npm install
npm run build
npm run start  # Production server at localhost:3000
```

### Cloud Deployment

#### Vercel (Frontend)
```bash
cd frontend
npm install -g vercel
vercel deploy
```
Set `NEXT_PUBLIC_API_BASE_URL` to your backend URL in Vercel environment variables.

#### Railway/Render (Backend)
1. Push repo to GitHub
2. Connect to Railway/Render
3. Set environment variables
4. Deploy automatically on push

#### AWS (Full Stack)
- **Backend**: ECS Fargate or EC2
- **Frontend**: S3 + CloudFront or Vercel
- **Database**: RDS PostgreSQL
- **Cache**: ElastiCache Redis
- **Search**: Lambda functions for DuckDuckGo

## 🔧 Configuration

### Environment Variables

```env
# App
APP_NAME=ai-search-engine
ENVIRONMENT=development

# LLM (Optional - leave empty to skip answer generation)
OPENAI_API_KEY=sk-proj-xxx
OPENAI_MODEL=gpt-4-mini
LLM_PROVIDER=openai

# Database
DATABASE_URL=postgresql+psycopg2://user:password@host:5432/aisearch
REDIS_URL=redis://localhost:6379/0

# Search
TOP_K=5  # Number of results to return

# Retrieval
CHUNK_SIZE=450
CHUNK_OVERLAP=80
VECTOR_STORE_DIR=vector_store

# CORS
ALLOWED_ORIGINS=http://localhost:3001,http://localhost:3000
```

## 🎯 RAG Pipeline

1. **Document Upload** → Files stored in PostgreSQL
2. **Chunking** → Text split with overlap (450 chars, 80 overlap)
3. **Embedding** → sentence-transformers generates vectors
4. **Indexing** → FAISS stores vectors for fast retrieval
5. **Query** → User question embedded & FAISS searches
6. **Ranking** → Top-K results retrieved
7. **Augmentation** → Web search supplements results
8. **Generation** → OpenAI generates answer from context
9. **Response** → Answer + sources returned to UI

## 🧪 Testing

### Health Check
```bash
curl http://localhost:8001/health
```

### Example Search
```bash
curl -X POST http://localhost:8001/search \
  -H "Content-Type: application/json" \
  -d '{"query": "What is artificial intelligence?", "top_k": 5}'
```

## 📊 Performance

- **Web Search**: ~1-2s (DuckDuckGo)
- **Document Retrieval**: ~100ms (FAISS on CPU)
- **Answer Generation**: ~2-4s (OpenAI API)
- **Total Latency**: 3-8s (depends on model)

## 🔒 Security

- ✅ CORS configured for localhost development
- ✅ Environment variables for secrets (`.env` not in git)
- ✅ PostgreSQL user isolation
- ✅ FastAPI dependency injection for DB sessions
- ✅ Input validation on all endpoints

**Production Security**:
- Use environment variable manager (AWS Secrets Manager, HashiCorp Vault)
- Enable HTTPS/TLS
- Restrict CORS to known origins
- Use strong database passwords
- Enable PostgreSQL SSL connections

## 🤝 Contributing

1. Fork the repo
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## 📝 License

MIT License - see [LICENSE](LICENSE) file

## 🙋 Support

- 📖 [FastAPI Docs](https://fastapi.tiangolo.com/)
- 📖 [Next.js Docs](https://nextjs.org/docs)
- 🐛 [Report Issues](https://github.com/yourusername/ai-search-engine/issues)
- 💬 [Discussions](https://github.com/yourusername/ai-search-engine/discussions)

## 🌟 Roadmap

- [ ] Fine-tuned embeddings for better retrieval
- [ ] Multi-language support
- [ ] Streaming responses
- [ ] Document preview in UI
- [ ] Advanced filters (date, source, type)
- [ ] User authentication
- [ ] Usage analytics
- [ ] Batch processing API
- [ ] Reranking with cross-encoders
- [ ] Mobile app

## 🎓 Learn More

- [Retrieval-Augmented Generation (RAG)](https://arxiv.org/abs/2005.11401)
- [FAISS: Efficient Similarity Search](https://github.com/facebookresearch/faiss)
- [Sentence Transformers](https://www.sbert.net/)
- [FastAPI Best Practices](https://fastapi.tiangolo.com/deployment/concepts/)

---

**Made with ❤️ for AI & Search**
