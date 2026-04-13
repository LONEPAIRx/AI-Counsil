# 🧠 AI Council

**Multi-Model AI Comparison Platform** — Ask any question, watch GPT-4, Gemini, and your local Ollama model answer simultaneously, compare side by side with scores, metrics, system stats, and token usage.

![Battle Mode](https://img.shields.io/badge/Mode-Battle-818cf8) ![RAG](https://img.shields.io/badge/Mode-Document%20RAG-10b981) ![Local AI](https://img.shields.io/badge/Ollama-Local%20AI-f59e0b)

---

## ✨ Features

### Core
- **Multi-Model Battle Mode** — All 3 models answer simultaneously in parallel
- **Side-by-Side Comparison** — Three columns, one per model
- **Streaming Responses** — Token-by-token live typing effect via SSE
- **Model Toggle** — Enable/disable any model before asking
- **Switch Ollama Model** — Dropdown to select local models

### Scoring & Metrics
- **Response Time** — Seconds per model
- **Tokens Used** — Input + output tokens per model
- **Tokens Per Second** — Speed metric
- **Estimated Cost** — Per-token cost (Ollama = $0.00)
- **AI Judge Score** — GPT-4o-mini scores each answer 1-10
- **User Vote** — Thumbs up on the best answer

### System Monitoring (Live, every 2s)
- CPU Usage % (per-core), RAM, GPU VRAM, GPU Temperature, Disk

### Document Mode (RAG)
- Drag-and-drop file upload (PDF, TXT, MD, CSV)
- ChromaDB vector store with local embeddings
- RAG toggle between general and document mode
- Source citations in responses

### Memory & History
- Persistent chat history as JSON
- History sidebar with browse and reload
- Context window (last 6 messages)
- Export as JSON or plain text

### Prompt Tools
- Pre-built templates (Code Review, ELI5, Debug, Summarize, Translate)
- System prompt editor
- Prompt history chips

### UI/UX
- Dark/Light mode
- Copy, expand, vote buttons
- Loading skeletons
- Error handling banners
- Toast notifications

---

## 🛠 Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | HTML + CSS + Vanilla JS |
| Backend | Python + FastAPI |
| LLM Orchestration | LangChain |
| Cloud Models | OpenAI GPT-4o, Google Gemini 1.5 Pro |
| Local Model | Ollama (any model) |
| Vector DB | ChromaDB (local) |
| Embeddings | sentence-transformers (local, free) |
| Streaming | Server-Sent Events (SSE) |
| System Metrics | psutil + GPUtil |
| History | JSON files |

---

## 🚀 Quick Start

### Prerequisites
- **Python 3.10+**
- **Ollama** installed and running (`ollama serve`)
- At least one Ollama model pulled (`ollama pull llama3`)
- **OpenAI API key** (for GPT-4) — optional but recommended
- **Google API key** (for Gemini) — optional but recommended

### 1. Setup

```bash
# Clone or navigate to project
cd ai-council

# Run setup script (Windows)
scripts\setup.bat
```

### 2. Configure API Keys

Edit `backend/.env`:
```env
OPENAI_API_KEY=sk-your-key-here
GOOGLE_API_KEY=AIza-your-key-here
```

### 3. Start Ollama

```bash
ollama serve
# In another terminal:
ollama pull llama3
```

### 4. Start Backend

```bash
scripts\start_backend.bat
# Or manually:
cd backend
python -m uvicorn main:app --reload --port 8000
```

### 5. Open Frontend

Open `frontend/index.html` in your browser, or serve it:
```bash
cd frontend
python -m http.server 3000
# Open http://localhost:3000
```

### 6. Share with Others (Demo)

```bash
# Install ngrok: https://ngrok.com/download
scripts\start_ngrok.bat
# Update backend URL in app settings to the ngrok URL
```

---

## 📁 Project Structure

```
ai-council/
├── backend/                    # Python FastAPI backend
│   ├── main.py                 # All API routes
│   ├── models/                 # LLM connections
│   ├── chains/                 # LangChain chains & prompts
│   ├── memory/                 # Chat history
│   ├── vectordb/               # ChromaDB & RAG
│   ├── metrics/                # System & token metrics
│   └── utils/                  # Helpers
├── frontend/                   # Static HTML/CSS/JS
│   ├── index.html
│   ├── css/
│   └── js/
├── scripts/                    # Setup & utility scripts
└── README.md
```

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| GET | `/models` | List available models |
| GET | `/models/ollama/list` | List local Ollama models |
| POST | `/ask` | Battle mode (non-streaming) |
| GET | `/ask/stream` | Battle mode (SSE streaming) |
| POST | `/ask/single` | Single model query |
| POST | `/ask/rag` | Document mode query |
| POST | `/judge` | AI judge scoring |
| POST | `/documents/upload` | Upload document to ChromaDB |
| GET | `/documents/list` | List stored documents |
| DELETE | `/documents/{id}` | Remove document |
| GET | `/history` | List conversations |
| GET | `/history/{id}` | Get conversation |
| DELETE | `/history/{id}` | Delete conversation |
| GET | `/metrics/system` | System stats |
| GET | `/templates` | Prompt templates |

API docs auto-generated at: `http://localhost:8000/docs`

---

## 💰 Cost Estimates

| Model | Input (per 1M tokens) | Output (per 1M tokens) |
|-------|----------------------|----------------------|
| GPT-4o | $2.50 | $10.00 |
| Gemini 1.5 Pro | $0.35 | $1.05 |
| Ollama (Local) | **$0.00** | **$0.00** |

---

## 📝 License

MIT License — Built by Aman Maheshwari

---

## 🔗 Built With

- [LangChain](https://langchain.com) — LLM Orchestration
- [FastAPI](https://fastapi.tiangolo.com) — Backend Framework
- [ChromaDB](https://trychroma.com) — Vector Database
- [Ollama](https://ollama.ai) — Local LLM Runtime
- [Sentence Transformers](https://sbert.net) — Local Embeddings
