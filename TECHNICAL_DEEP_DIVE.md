# AI Council — The Complete Technical Deep-Dive & Project History

> **Author**: Aman (with AI assistance across GPT-4, Gemini, Claude, and Antigravity sessions)
> **Project**: AI Council — Multi-Model AI Comparison Platform
> **Location**: `C:\ASAP Job Prep\Lang Chain Project\ai-council\`
> **Date**: April 2026

---

## Table of Contents

1. [Project Genesis & Philosophy](#i-project-genesis--philosophy)
2. [Complete Technology Stack](#ii-complete-technology-stack)
3. [Project File Structure — Every File Explained](#iii-project-file-structure--every-file-explained)
4. [Backend Architecture — The Engine](#iv-backend-architecture--the-engine)
5. [Frontend Architecture — The Workspace](#v-frontend-architecture--the-workspace)
6. [The Streaming System — Real-Time Token Delivery](#vi-the-streaming-system--real-time-token-delivery)
7. [The RAG Pipeline — Document Mode](#vii-the-rag-pipeline--document-mode)
8. [The AI Judge System](#viii-the-ai-judge-system)
9. [System Metrics & Hardware Telemetry](#ix-system-metrics--hardware-telemetry)
10. [History & Persistence Layer](#x-history--persistence-layer)
11. [The Monochrome Design System](#xi-the-monochrome-design-system)
12. [The "hello Aman" Landing Experience](#xii-the-hello-aman-landing-experience)
13. [Dynamic Layout Engine](#xiii-dynamic-layout-engine)
14. [The Stop Generation Feature](#xiv-the-stop-generation-feature)
15. [Complete Bug Log — Every Problem We Faced](#xv-complete-bug-log--every-problem-we-faced)
16. [Complete Feature Ledger](#xvi-complete-feature-ledger)
17. [DevOps & Scripts](#xvii-devops--scripts)
18. [Configuration & Environment Variables](#xviii-configuration--environment-variables)
19. [Security Considerations](#xix-security-considerations)
20. [How to Run the Project](#xx-how-to-run-the-project)

---

## I. Project Genesis & Philosophy

### Why This Project Exists
The AI Council was born from a specific need: Aman wanted a **unified local-first workspace** to compare how different LLMs respond to the same prompt, side by side, in real time. The commercial alternatives (ChatGPT, Gemini web) are siloed — you can't see GPT-4 and Gemini answer the same question simultaneously. And none of them let you run a **local model on your own GPU** alongside them.

### Core Design Principles
1. **Local-First**: The 12GB NVIDIA GPU on Aman's Windows machine is the primary inference engine. Cloud APIs (OpenAI, Google) are secondary and optional.
2. **No-Framework Frontend**: The UI is built entirely in Vanilla HTML/CSS/JS — no React, no Vue, no build step. This means zero compilation, instant loading, and full control. You open `index.html` and it works.
3. **Monochrome Minimalism**: After the initial "vibe-coded" colorful version, the entire design was stripped down to a stark Black & White palette to remove distractions and feel premium.
4. **Personalization**: The app is tailored specifically for Aman — from the cursive "hello Aman" greeting to the Ollama-first layout.

### Evolution of the Project
The project went through several distinct phases across multiple AI-assisted coding sessions:

| Phase | What Happened |
|:------|:-------------|
| **Phase 1: Foundation** | Built the core FastAPI backend with LangChain, connected OpenAI GPT-4o-mini, Google Gemini, and Ollama. Created the basic "Battle Mode" UI. |
| **Phase 2: Features** | Added RAG/Document Mode with ChromaDB, the AI Judge system, system metrics monitoring, conversation history, prompt templates, and voting. |
| **Phase 3: Streaming** | Replaced the blocking request/response pattern with Server-Sent Events (SSE) for real-time token-by-token streaming — giving it the "ChatGPT feel." |
| **Phase 4: GPU Optimization** | Fought the "Ollama RAM trap" where the 20B model was trying to load into system RAM instead of the 12GB GPU VRAM. Configured `num_gpu` layers and context window sizes. |
| **Phase 5: UI Revamp** | Complete aesthetic overhaul to monochrome B&W. Added the "hello Aman" landing, dynamic column layout, and stripped all colorful "vibe-coded" elements. |
| **Phase 6: Bug Crushing** | Fixed blank history bug (streaming responses not being saved), chat switching state corruption, and light mode visibility issues. |
| **Phase 7: Polish** | Added the Stop Generation button, cleaned up the favicon to an "AI" logo, fixed light mode metrics contrast. |

---

## II. Complete Technology Stack

### Backend — Python

| Library | Version | Purpose |
|:--------|:--------|:--------|
| `fastapi` | 0.111.0 | The core API server. Handles all HTTP routes and SSE streaming endpoints. |
| `uvicorn[standard]` | 0.29.0 | ASGI server that actually runs the FastAPI app. The `[standard]` extra includes `uvloop` and `httptools` for performance. |
| `python-multipart` | 0.0.9 | Required by FastAPI for file upload handling (`UploadFile`). Without this, the `/documents/upload` endpoint would crash. |
| `python-dotenv` | 1.0.1 | Loads API keys and config from the `.env` file into `os.environ` at startup. |
| `sse-starlette` | 2.1.0 | The `EventSourceResponse` class that converts Python async generators into SSE streams. This is what makes real-time streaming possible. |
| `langchain` | 0.2.16 | The core LangChain framework. Provides `PromptTemplate`, message types (`HumanMessage`, `SystemMessage`), and the `astream` interface. |
| `langchain-community` | 0.2.16 | Community integrations. Used here for `HuggingFaceEmbeddings` (the local sentence-transformer for RAG). |
| `langchain-openai` | 0.1.25 | The `ChatOpenAI` class that connects to the OpenAI API. |
| `langchain-google-genai` | 1.0.10 | The `ChatGoogleGenerativeAI` class that connects to the Google Gemini API. |
| `langchain-ollama` | 0.1.3 | The `ChatOllama` class that connects to the locally running Ollama server. |
| `chromadb` | 0.5.23 | The vector database for Document Mode (RAG). Stores document embeddings locally on disk using HNSW indexing with cosine similarity. |
| `pypdf` | 4.2.0 | PDF parsing library used by `PyPDFLoader` to extract text from uploaded PDFs page by page. |
| `psutil` | 5.9.8 | Cross-platform system metrics. Reads CPU usage (total + per-core), RAM (used/total), disk usage, and attempts to read CPU temperature (Linux only). |
| `GPUtil` | 1.4.0 | NVIDIA-specific GPU metrics. Reads VRAM usage, GPU utilization percentage, and GPU temperature. Only works with NVIDIA GPUs. |
| `tiktoken` | 0.7.0 | OpenAI's tokenizer. Used in `TokenTracker` to accurately count tokens for cost estimation. Falls back to character-based estimation for non-OpenAI models. |
| `pydantic` | 2.7.1 | Data validation for all FastAPI request bodies (`AskRequest`, `JudgeRequest`, `VoteRequest`, etc.). |
| `httpx` | 0.27.0 | Async HTTP client used to communicate with the Ollama REST API (health checks and model listing at `localhost:11434`). |
| `sentence-transformers` | 3.0.1 | Provides the `all-MiniLM-L6-v2` model (~90MB) that runs locally on CPU to generate 384-dimensional embeddings for RAG. |

### Frontend — Vanilla JS

| Technology | Purpose |
|:-----------|:--------|
| **HTML5** | Single `index.html` file with semantic structure. No templating engine. |
| **CSS3 with Custom Properties** | 70+ CSS variables (design tokens) defined in `:root` for instant theme switching between dark and light mode. |
| **Vanilla JavaScript (ES6+)** | 7 JS modules using the IIFE (Immediately Invoked Function Expression) module pattern. No import/export, no bundler. |
| **EventSource API** | Browser-native SSE client that connects to the backend's `/ask/stream` endpoint for real-time token delivery. |
| **LocalStorage** | Persists user preferences: theme choice (`ai_council_theme`), prompt history (`ai_council_prompts`), and backend URL (`ai_council_backend_url`). |
| **Google Fonts** | Three font families loaded: `Inter` (UI text), `JetBrains Mono` (code/metrics), `Dancing Script` (cursive greeting). |
| **FormData API** | Used in the API module for multipart file uploads to the document ingestion endpoint. |

### AI Models Used

| Model ID | Display Name | Provider | Context Window | Cost/1M Tokens (In/Out) | Notes |
|:---------|:-------------|:---------|:---------------|:------------------------|:------|
| `gpt4` | GPT-4o mini | OpenAI | 128K tokens | $0.15 / $0.60 | Fast, cheap, very capable. Used for judging too. |
| `gemini` | Gemini Pro | Google | 1M tokens | $0.075 / $0.30 | Cheapest per token. `convert_system_message_to_human=True` because Gemini doesn't natively support system messages. |
| `ollama` | gpt-oss:20b | Local (Ollama) | 8K tokens (configured to 2K) | Free | Runs on Aman's 12GB NVIDIA GPU. `num_gpu=35` forces 35 layers to GPU. `num_ctx=2048` to fit in VRAM. |

### Embedding Model

| Model | Provider | Dimensions | Size | Device |
|:------|:---------|:-----------|:-----|:-------|
| `all-MiniLM-L6-v2` | HuggingFace / Sentence-Transformers | 384 | ~90MB | CPU (local, free, no API key) |

---

## III. Project File Structure — Every File Explained

```
ai-council/
├── backend/
│   ├── main.py                          # FastAPI app: 20 API routes, CORS, lifespan events
│   ├── requirements.txt                 # 16 Python dependencies with pinned versions
│   ├── .env                             # API keys (gitignored)
│   ├── .env.example                     # Template for .env with placeholder keys
│   │
│   ├── chains/
│   │   ├── __init__.py                  # Package marker
│   │   ├── battle_chain.py              # Parallel model execution via asyncio.gather
│   │   ├── judge_chain.py               # AI Judge: GPT-4o-mini scores all 3 responses
│   │   ├── prompt_templates.py          # 3 LangChain PromptTemplates + 6 user templates
│   │   └── rag_chain.py                 # RAG pipeline: retrieve → format → ask all models
│   │
│   ├── models/
│   │   ├── __init__.py                  # Package marker
│   │   ├── model_registry.py            # Central registry: get_model(), get_available_models()
│   │   ├── openai_model.py              # ChatOpenAI wrapper (GPT-4o-mini, temp=0.7)
│   │   ├── gemini_model.py              # ChatGoogleGenerativeAI wrapper (gemini-pro, temp=0.7)
│   │   └── ollama_model.py              # ChatOllama wrapper with GPU config (num_gpu=35)
│   │
│   ├── memory/
│   │   ├── __init__.py                  # Package marker
│   │   ├── history_manager.py           # JSON-based conversation CRUD (create, add, load, delete, export)
│   │   └── conversations/               # Directory of conv_*.json files
│   │       ├── conv_1776083103.json
│   │       ├── conv_1776083369.json
│   │       └── ... (one file per conversation)
│   │
│   ├── metrics/
│   │   ├── __init__.py                  # Package marker
│   │   ├── system_metrics.py            # psutil + GPUtil: CPU, RAM, GPU, Disk collection
│   │   └── token_tracker.py             # Per-invocation: timing, token counting, cost, TPS
│   │
│   ├── vectordb/
│   │   ├── __init__.py                  # Package marker
│   │   ├── chroma_manager.py            # ChromaDB operations: add, query, list, delete documents
│   │   ├── embedder.py                  # Singleton HuggingFaceEmbeddings (all-MiniLM-L6-v2)
│   │   └── chroma_store/                # ChromaDB's on-disk persistence directory
│   │
│   ├── utils/
│   │   ├── __init__.py                  # Package marker
│   │   ├── config.py                    # Central config: env vars, model pricing, defaults
│   │   └── streaming.py                 # SSE streaming engine: producer/consumer with asyncio queues
│   │
│   └── venv/                            # Python virtual environment (not tracked in git)
│
├── frontend/
│   ├── index.html                       # Single-page app: ~394 lines, all UI components
│   │
│   ├── css/
│   │   ├── main.css                     # 978 lines: 70+ CSS variables, layout, components, intro overlay
│   │   ├── components.css               # 468 lines: modals, toasts, upload areas, error banners
│   │   └── dark-mode.css                # 40 lines: light mode overrides (dark is default)
│   │
│   └── js/
│       ├── api.js                       # API client: 22 endpoints mapped to fetch/EventSource calls
│       ├── app.js                       # 764 lines: central state, event listeners, all UI orchestration
│       ├── document-mode.js             # RAG toggle, file upload (drag & drop), document list management
│       ├── history.js                   # Sidebar history: load, render, select, delete conversations
│       ├── metrics-panel.js             # Polls /metrics/system every 2 seconds, updates progress bars
│       ├── streaming.js                 # SSE client: manages EventSource, token routing, completion
│       └── utils.js                     # Helpers: toast notifications, markdown formatting, clipboard, diff
│
└── scripts/
    ├── setup.bat                        # One-click setup: creates venv, installs deps, creates .env
    ├── start_backend.bat                # Activates venv, runs uvicorn on port 8000
    ├── start_ngrok.bat                  # Opens ngrok tunnel for remote demo sharing
    └── test_models.py                   # Diagnostic script: tests all 3 model connections
```

---

## IV. Backend Architecture — The Engine

### 4.1 FastAPI Application (`main.py`)

The backend is a single FastAPI application with **20 API endpoints** organized into 8 groups:

#### API Route Map

| Method | Route | Purpose | Request Body |
|:-------|:------|:--------|:-------------|
| `GET` | `/health` | Health check — returns `{"status": "ok"}` | — |
| `GET` | `/models` | Lists all 3 models with availability status | — |
| `GET` | `/models/ollama/list` | Lists locally installed Ollama models (calls Ollama's `/api/tags`) | — |
| `GET` | `/models/info/{model_name}` | Detailed info: context length, cost, provider | — |
| `POST` | `/ask` | **Non-streaming battle**: runs all enabled models in parallel, returns all results at once | `AskRequest` |
| `POST` | `/ask/single` | Runs a single specified model | `SingleAskRequest` |
| `GET` | `/ask/stream` | **SSE streaming battle**: real-time token-by-token delivery from all models simultaneously | Query params |
| `POST` | `/judge` | AI Judge: GPT-4o-mini scores all 3 responses, picks a winner | `JudgeRequest` |
| `POST` | `/documents/upload` | Upload PDF/TXT/MD/CSV → chunk → embed → store in ChromaDB | Multipart form |
| `GET` | `/documents/list` | List all documents with chunk counts | — |
| `DELETE` | `/documents/{doc_id}` | Delete a document and all its chunks from ChromaDB | — |
| `POST` | `/ask/rag` | RAG battle: retrieve relevant chunks, then ask all models with context | `RagAskRequest` |
| `GET` | `/history` | List all saved conversations (summaries only) | — |
| `GET` | `/history/{conv_id}` | Get full conversation with all messages | — |
| `DELETE` | `/history/{conv_id}` | Delete a conversation | — |
| `GET` | `/history/{conv_id}/export` | Export conversation as JSON or plain text | — |
| `POST` | `/history/vote` | Record user's vote for the best model response | `VoteRequest` |
| `GET` | `/metrics/system` | CPU, RAM, GPU, Disk usage (polled every 2s by frontend) | — |
| `GET` | `/templates` | List all 6 pre-built prompt templates | — |

#### CORS Configuration
```python
allow_origins=CORS_ORIGINS + ["*"]  # Allows all origins in development
allow_credentials=True
allow_methods=["*"]
allow_headers=["*"]
```
The `CORS_ORIGINS` list from `.env` includes `localhost:3000`, `localhost:5500`, and `127.0.0.1:5500`. The wildcard `"*"` was added during development to prevent CORS errors when opening `index.html` directly as a file.

#### Lifespan Events
On startup, the app checks if Ollama is reachable at `localhost:11434`. If not, it logs a warning but **does not crash** — this ensures the app still works even if only cloud models are available.

### 4.2 Model Registry (`models/model_registry.py`)

The registry is the central lookup for all 3 model providers. It stores metadata (display name, context length, cost per 1M tokens) and exposes two key functions:

- **`get_model(model_name, streaming, ollama_model)`**: Factory function. Returns a LangChain chat model instance configured for the given provider.
- **`get_available_models()`**: Async health check that reports which providers are currently reachable.

### 4.3 Individual Model Providers

#### OpenAI (`models/openai_model.py`)
- **Model**: `gpt-4o-mini`
- **Temperature**: 0.7 (for responses), 0.3 (for judging — lower temperature = more deterministic scoring)
- **Streaming**: Supported via LangChain's `ChatOpenAI(streaming=True)`
- **Key check**: `is_openai_configured()` returns `False` if the key is empty or the placeholder `sk-...`

#### Gemini (`models/gemini_model.py`)
- **Model**: `gemini-pro`
- **Temperature**: 0.7
- **Special config**: `convert_system_message_to_human=True` — Gemini doesn't natively support `SystemMessage`, so LangChain converts it to a `HumanMessage` prefixed with "System: "
- **Key check**: `is_gemini_configured()` returns `False` if the key is empty or the placeholder `AIza...`

#### Ollama (`models/ollama_model.py`)
- **Default model**: `gpt-oss:20b` (configurable via `.env`)
- **Temperature**: 0.7
- **GPU optimization parameters**:
  - `num_gpu=35`: Forces 35 transformer layers to GPU VRAM (critical for the 20B model on a 12GB card)
  - `num_ctx=2048`: Reduces context window from 8K to 2K to save VRAM
  - `keep_alive="10m"`: Keeps the model loaded in VRAM for 10 minutes after last use (avoids slow cold starts)
- **Health check**: `check_ollama_health()` makes an async HTTP GET to `http://localhost:11434/api/tags` with a 3-second timeout
- **Model listing**: `list_ollama_models()` calls the same endpoint and parses the response to show model name, size, and last modified date

### 4.4 Battle Chain (`chains/battle_chain.py`)

The "Battle" is the core feature. When the user asks a question:

1. The `run_battle()` function receives the question and a list of enabled models
2. It creates one `asyncio` task per model using `run_single_model()`
3. `asyncio.gather()` runs them all **simultaneously**
4. Each model gets the same prompt formatted with `BATTLE_PROMPT` (which includes chat history)
5. Results are collected with individual `TokenTracker` metrics
6. Any exceptions are caught per-model (one model failing doesn't crash the others)

### 4.5 Prompt Templates (`chains/prompt_templates.py`)

Three system-level prompts and six user-facing templates:

**System Prompts (LangChain `PromptTemplate`):**

| Template | Input Variables | Purpose |
|:---------|:---------------|:--------|
| `BATTLE_PROMPT` | `chat_history`, `question` | Standard Q&A with context. Instructs the model to be "helpful, accurate, and concise." |
| `RAG_PROMPT` | `context`, `chat_history`, `question` | Forces answers to use ONLY the provided document context. Instructs models to cite which document/section they used. |
| `JUDGE_PROMPT` | `question`, `response_a`, `response_b`, `response_c` | Instructs GPT-4o-mini to score each response 1-10 on accuracy, clarity, completeness, and conciseness. Returns structured JSON. |

**User Templates (pre-built prompts):**

| Key | Name | Icon | What it does |
|:----|:-----|:-----|:------------|
| `code_review` | Code Review | 🔍 | Reviews code for bugs, performance, best practices |
| `eli5` | Explain Like I'm 5 | 👶 | Simplifies complex concepts |
| `debug` | Debug This | 🐛 | Finds and fixes bugs in code |
| `summarize` | Summarize | 📝 | Creates concise summaries with key takeaways |
| `translate` | Translate | 🌐 | Translates text (defaults to English↔Spanish) |
| `essay_writing` | Essay Writing | ✍️ | Writes structured essays with intro/body/conclusion |

---

## V. Frontend Architecture — The Workspace

### 5.1 Module System

The frontend uses 7 IIFE (Immediately Invoked Function Expression) modules that communicate through their public APIs:

```
App ──────── orchestrates everything
├── API ──── HTTP/SSE calls to backend
├── Streaming ── manages EventSource connections
├── History ──── sidebar conversation list
├── MetricsPanel ── system resource monitoring
├── DocumentMode ── file upload & RAG toggle
└── Utils ──── shared helpers (toast, format, copy, diff)
```

### 5.2 State Management (`App.state`)

All application state lives in a single object inside the `App` module:

```javascript
const state = {
    conversationId: null,           // Current conversation ID (e.g., "conv_1776083103")
    currentMode: 'battle',          // 'battle' | 'document' | 'chat'
    enabledModels: ['ollama'],      // Which columns are visible (default: Ollama only)
    ollamaModel: null,              // Selected Ollama model name
    systemPrompt: '',               // Custom system prompt from settings
    ragMode: false,                 // Whether Document Mode is active
    isLoading: false,               // Whether models are currently generating
    responses: { gpt4: '', gemini: '', ollama: '' },  // Accumulated response text
    theme: localStorage.getItem('ai_council_theme') || 'dark',
    promptHistory: JSON.parse(localStorage.getItem('ai_council_prompts') || '[]'),
};
```

### 5.3 API Client (`api.js`)

The API module is a clean wrapper around `fetch` and `EventSource`:

- **Generic `request()` function**: Handles all JSON endpoints with error parsing, "Failed to fetch" detection, and base URL management
- **`askStream()` function**: Returns a raw `EventSource` object connected to `/ask/stream` with query parameters
- **Base URL persistence**: Stored in `localStorage` so you can point the frontend at a remote backend (e.g., via ngrok) and it remembers across sessions
- **22 endpoints mapped**: health, models, ask (3 variants), judge, documents (3), history (5), metrics, templates

### 5.4 Event Listeners (set up in `setupEventListeners()`)

| Element | Event | Action |
|:--------|:------|:-------|
| `#ask-btn` | click | Triggers `handleAsk()` |
| `#stop-btn` | click | Triggers `handleStop()` |
| `#prompt-input` | keydown (Enter) | Submits prompt (Shift+Enter for newline) |
| `#prompt-input` | input | Auto-resizes textarea height (max 200px) |
| `.mode-btn` | click | Switches between Battle/Document/Chat modes |
| `#theme-toggle` | click | Toggles dark/light theme |
| `#settings-btn` | click | Opens settings modal |
| `#sidebar-toggle` | click | Collapses/expands sidebar |
| `#new-chat-btn` | click | Resets conversation state |
| `.model-toggle` | click | Enables/disables a model column |
| `#rag-toggle` | click | Toggles RAG mode |
| `#templates-btn` | click | Opens templates dropdown |
| `#upload-btn` | click | Opens upload modal |
| `#begin-btn` | click | Dismisses intro overlay, focuses input |
| `#fullscreen-close` | click | Closes fullscreen response view |
| `#modal-close` | click | Closes settings modal |
| `#save-system-prompt` | click | Saves system prompt and backend URL |
| `#ollama-model-select` | change | Updates selected Ollama model |
| `document` | click (outside dropdown) | Closes any open dropdown menus |

---

## VI. The Streaming System — Real-Time Token Delivery

### 6.1 How It Works End-to-End

This is the most complex subsystem in the project. Here's the full flow:

```
User types prompt → App.handleAsk()
    → Streaming.startStream()
        → API.askStream() creates EventSource connected to /ask/stream
            → Backend: event_generator() async generator
                → stream_battle() creates asyncio tasks per model
                    → stream_single_model() calls model.astream()
                        → Each token yields JSON via asyncio.Queue
                → Tokens are yielded as SSE events
        → Frontend: EventSource receives events
            → 'init' event → saves conversationId
            → 'token' events → appendToken() adds text + typing cursor
            → model 'done' → removeCursor(), formatResponse(), show metrics
            → 'complete' event → setLoading(false), History.load()
```

### 6.2 Backend Streaming Engine (`utils/streaming.py`)

The streaming engine uses a **producer-consumer pattern with asyncio queues**:

1. **`stream_battle()`** creates one `asyncio.Queue` per model and one `asyncio.Task` per model
2. Each **producer task** calls `stream_single_model()` which uses LangChain's `model.astream()` to get tokens one at a time
3. Tokens are put into the model's queue as JSON strings: `{"model": "ollama", "token": "The", "done": false}`
4. The **consumer loop** iterates over all queues with `get_nowait()`, yielding any available tokens
5. A 10ms `asyncio.sleep()` prevents busy-waiting
6. When a model finishes, it sends a final event with `"done": true`, `"full_response"`, and `"metrics"`
7. The `TokenTracker` records `mark_first_token()` when the first token arrives (for TTFT measurement)

### 6.3 Frontend SSE Client (`streaming.js`)

- Maintains a `currentEventSource` reference for the active stream
- `stopStream()` calls `eventSource.close()` — this is what the Stop button triggers
- `isStreaming()` checks if a stream is active
- Tracks `responses[model]` (accumulated text) and `metrics[model]` locally
- Calls `onToken(model, token)` which triggers `App.appendToken()` in the main module

### 6.4 The Persistence Fix

**The critical bug**: The streaming system was "fire and forget" — tokens were displayed in real-time but **never saved** to the conversation JSON files. When you switched chats, the data was gone.

**The fix** (in `main.py`): Added a `final_responses` dictionary inside `event_generator()` that accumulates tokens as they pass through. When the stream completes, it calls `add_response(conv_id, model, content, metrics)` for each model to permanently save the full text and metrics to the JSON file.

Also fixed: **Follow-up questions** in existing conversations weren't being saved. Added `add_user_message(conv_id, question)` when `conv_id` already exists.

---

## VII. The RAG Pipeline — Document Mode

### 7.1 Document Ingestion Flow

```
User drops PDF → DocumentMode.handleUpload()
    → API.uploadDocument(file) → FormData POST to /documents/upload
        → Backend saves to tempfile
        → PyPDFLoader extracts text (or plain text read for .txt/.md/.csv)
        → RecursiveCharacterTextSplitter splits into chunks
            - chunk_size: 500 characters
            - chunk_overlap: 50 characters
        → HuggingFaceEmbeddings (all-MiniLM-L6-v2) generates 384-dim vectors
        → ChromaDB stores chunks + embeddings + metadata
        → Returns doc_id, chunk count
    → Frontend auto-enables RAG mode
    → Toast: "Uploaded 'file.pdf' — 42 chunks created"
```

### 7.2 RAG Query Flow

```
User asks question with RAG enabled → App.handleRagAsk()
    → API.askRag() → POST /ask/rag
        → Backend: run_rag_battle()
            → Step 1: query_documents(question)
                → Embeds the question using all-MiniLM-L6-v2
                → ChromaDB cosine similarity search, top 5 chunks
            → Step 2: Format context with source citations
                → "[Source: resume.pdf, Chunk 3]\n{chunk text}"
            → Step 3: run_rag_single_model() for each enabled model
                → Uses RAG_PROMPT which says "Answer using ONLY the provided context"
                → Returns response + sources with relevance scores
```

### 7.3 ChromaDB Configuration

- **Collection name**: `ai_council_docs`
- **Distance metric**: Cosine similarity (`hnsw:space: cosine`)
- **Persistence**: On-disk at `backend/vectordb/chroma_store/`
- **Lazy initialization**: ChromaDB client is only created when first needed (avoids slow startup)
- **Document IDs**: MD5 hash of `{filename}_{timestamp}`, truncated to 12 chars
- **Chunk IDs**: `{doc_id}_chunk_{i}`
- **Metadata per chunk**: source filename, doc_id, chunk_id, total_chunks, added_at timestamp

### 7.4 Supported File Types

| Extension | Parser | Notes |
|:----------|:-------|:------|
| `.pdf` | `PyPDFLoader` | Extracts text page by page, joins with newlines |
| `.txt` | `open().read()` | Direct UTF-8 read |
| `.md` | `open().read()` | Treated as plain text |
| `.csv` | `open().read()` | Treated as plain text (no structured parsing) |

---

## VIII. The AI Judge System

### 8.1 How Judging Works

When at least 2 models have responded, `App.triggerJudge()` fires automatically:

1. Sends all 3 responses (or "(No response)" for disabled/errored models) to `/judge`
2. Backend creates a separate `ChatOpenAI` instance with `temperature=0.3` (more deterministic)
3. The `JUDGE_PROMPT` asks GPT-4o-mini to score each response 1-10 on: **accuracy, clarity, completeness, conciseness**
4. Expected JSON output format:
   ```json
   {
     "scores": {
       "gpt4": {"score": 8, "reason": "Clear and accurate..."},
       "gemini": {"score": 7, "reason": "Good but verbose..."},
       "ollama": {"score": 9, "reason": "Concise and correct..."}
     },
     "winner": "ollama",
     "summary": "Ollama provided the most balanced answer..."
   }
   ```
5. Frontend shows ⭐ scores on each column header and a 🏆 trophy banner for the winner

### 8.2 Edge Cases Handled

- **Markdown code blocks in response**: Judge sometimes wraps JSON in \`\`\`json...\`\`\` — the parser strips these
- **Invalid JSON**: Falls back gracefully with `"Could not parse judge response"`
- **OpenAI not configured**: Returns `"Judge unavailable — no OpenAI API key configured"`
- **Model errors**: Disabled/errored models are sent as `"(No response — model was disabled or errored)"`

---

## IX. System Metrics & Hardware Telemetry

### 9.1 Backend Collection (`metrics/system_metrics.py`)

Collected via `psutil` and `GPUtil`:

| Metric | Source | Data |
|:-------|:-------|:-----|
| **CPU** | `psutil.cpu_percent(interval=0.1)` | Total usage %, per-core %, temperature (Linux only), frequency MHz |
| **RAM** | `psutil.virtual_memory()` | Used GB, total GB, percentage |
| **GPU** | `GPUtil.getGPUs()[0]` | VRAM used/total GB, utilization %, temperature °C, GPU name |
| **Disk** | `psutil.disk_usage("/")` | Used GB, total GB, percentage |

GPU metrics are wrapped in try/except — if `GPUtil` isn't installed or no NVIDIA GPU exists, it returns `{"available": false}` and the frontend hides the GPU bar.

### 9.2 Frontend Polling (`metrics-panel.js`)

- Polls `/metrics/system` every **2 seconds** via `setInterval(update, 2000)`
- Updates 4 progress bars and their labels in the metrics bar at the top of the page
- Failures are **silently ignored** (metrics are non-critical)
- GPU metric container is hidden entirely if no GPU is detected

### 9.3 Per-Response Metrics (`metrics/token_tracker.py`)

Each model invocation is tracked with a `TokenTracker` instance:

| Metric | How It's Calculated |
|:-------|:-------------------|
| `input_tokens` | From `response_metadata.token_usage.prompt_tokens`, or estimated via `tiktoken` |
| `output_tokens` | From `response_metadata.token_usage.completion_tokens`, or estimated via `tiktoken` |
| `total_tokens` | `input_tokens + output_tokens` |
| `time_to_first_token_ms` | `(first_token_time - start_time) * 1000` — only for streaming |
| `total_response_time_seconds` | `end_time - start_time` |
| `tokens_per_second` | `output_tokens / total_time` — **this is the GPU speed indicator (TPS)** |
| `estimated_cost_usd` | `(input_tokens * price_per_1M_input / 1M) + (output_tokens * price_per_1M_output / 1M)` |

Token estimation fallback: If the model doesn't return token counts in metadata, `tiktoken` (OpenAI's tokenizer) is used. If tiktoken fails, it falls back to `len(text) // 4` (rough 4-chars-per-token estimate).

---

## X. History & Persistence Layer

### 10.1 Storage Format

Conversations are stored as individual JSON files in `backend/memory/conversations/`:

```json
{
  "id": "conv_1776083887",
  "title": "most populated country as of 2026",
  "created_at": "2026-04-13T18:08:07.935756",
  "updated_at": "2026-04-13T18:08:07.935766",
  "messages": [
    {
      "role": "user",
      "content": "most populated country as of 2026",
      "timestamp": "2026-04-13T18:08:07.935768"
    },
    {
      "role": "assistant",
      "model": "ollama",
      "content": "As of 2026, India is the most populated country...",
      "metrics": {
        "input_tokens": 45,
        "output_tokens": 120,
        "total_response_time_seconds": 3.42,
        "tokens_per_second": 35.1,
        "estimated_cost_usd": 0.0
      },
      "timestamp": "2026-04-13T18:08:11.123456"
    }
  ],
  "votes": {}
}
```

### 10.2 Key Operations

| Operation | Function | What it does |
|:----------|:---------|:------------|
| Create | `create_conversation(question)` | Creates conv with ID `conv_{unix_timestamp}`, title from first 60 chars of question |
| Add response | `add_response(conv_id, model, content, metrics)` | Appends assistant message with model name and metrics |
| Add follow-up | `add_user_message(conv_id, content)` | Appends user follow-up message |
| Load | `load_conversation(conv_id)` | Reads from disk, returns full JSON |
| List | `list_conversations()` | Scans directory, returns summaries sorted by `updated_at` DESC |
| Delete | `delete_conversation(conv_id)` | Deletes the JSON file |
| Export | `export_conversation(conv_id, format)` | Returns raw JSON or formatted plain text |
| Vote | `add_vote(conv_id, model, message_index)` | Records which model the user preferred |
| Chat history | `get_chat_history_text(conv_id, max_messages=6)` | Returns last 6 messages as formatted string for prompt injection |

### 10.3 Frontend History Switching (`App.switchToConversation`)

This was the source of a major bug (see Bug Log). The final working flow:

1. Fetch full conversation from backend via `API.getConversation(convId)`
2. Call `clearResponses()` to reset all columns to "Waiting..." state
3. Set `state.conversationId = convId`
4. Scan assistant messages to find which models were used → build `usedModels` Set
5. For each assistant message: populate the correct column with formatted HTML and restore metrics
6. Update `state.enabledModels` to match the conversation's models
7. Call `updateModelToggleUI()` and `updateGridColumns()` to sync the layout
8. Call `History.render()` to highlight the active item in the sidebar

---

## XI. The Monochrome Design System

### 11.1 Design Token Architecture

The entire visual identity is controlled by **70+ CSS custom properties** in `:root`:

**Color Palette (Dark Mode — Default):**
- Backgrounds: Pure black (`#000000`) → near-black (`#0a0a0a`, `#0f0f0f`, `#141414`)
- Text: White (`#ffffff`) → grey (`#aaaaaa`) → dark grey (`#555555`)
- Borders: Very dark grey (`#222222`) → medium grey (`#444444`)
- All accent colors: White (`#ffffff`) — no colored accents
- All model colors: Unified white — GPT, Gemini, Ollama all look the same
- Error: Red (`#ff3333`) — the only color in the system

**Color Palette (Light Mode — `[data-theme="light"]`):**
- Backgrounds: Off-white (`#f5f5f7`) → white (`#ffffff`) → light grey (`#d8d8d8`)
- Text: Near-black (`#1a1a2e`) → dark grey (`#4a4a60`) → medium grey (`#555555`)
- Borders: Light grey (`#e0e0e8`)
- Metrics: Absolute black (`#000000`) for CPU/RAM/GPU/Disk — ensures visibility
- Temperature: Dark red (`#cc0000`)

### 11.2 Typography

| Font | Weight(s) | Usage |
|:-----|:----------|:------|
| `Inter` | 300, 400, 500, 600, 700, 800 | All UI text, buttons, labels |
| `JetBrains Mono` | 400, 500, 600 | Code blocks, metrics values, response footers |
| `Dancing Script` | 700 | The cursive "hello" in the intro greeting — 14rem |

### 11.3 Component Neutralization

During the revamp, we systematically stripped color from every component:
- **Mode buttons**: Changed from colored active states to `background: #ffffff; color: #000`
- **New Chat button**: Changed from accent-colored to white-on-black with B&W hover
- **History active item**: Changed to `background: #ffffff; color: #000`
- **Toast notifications**: All types now use monochrome styling
- **Upload area**: Border and text neutralized to grey
- **Settings modal**: Background and buttons neutralized

---

## XII. The "hello Aman" Landing Experience

### 12.1 Structure

```html
<div id="intro-overlay">
    <div class="intro-content">
        <h1 class="intro-greeting"><i>hello</i> Aman</h1>
        <p class="intro-subtitle">The power of Unlimited LLM's in your local machine</p>
        <button class="begin-btn" id="begin-btn">Begin</button>
    </div>
</div>
```

### 12.2 Styling Details

- **Overlay**: Full-screen fixed positioning at `z-index: 10000`, pure black background
- **"hello"**: Wrapped in `<i>` tag, rendered in `Dancing Script` cursive at **14rem** (!), color `#333333` (dark grey on black for subtle contrast)
- **"Aman"**: Rendered at **10rem**, `font-weight: 800`, pure white
- **Subtitle**: Uppercase, letter-spacing `0.1em`, `font-weight: 300`, grey `#888888`
- **"Begin" button**: Transparent background, 1px white border, uppercase, `letter-spacing: 0.2em`. On hover: fills white, text goes black, letter-spacing expands to `0.3em`
- **Staggered animations**: Each element fades in from below with increasing delay (0.2s, 0.5s, 0.8s) using `@keyframes introFadeIn`
- **Dismissal**: Clicking "Begin" adds `.hidden` class which fades out with a 1-second `cubic-bezier` transition, then focuses the prompt input after 1 second

---

## XIII. Dynamic Layout Engine

### 13.1 How Column Toggling Works

The response area uses CSS Flexbox (with a 1px gap simulating borders):

```css
.response-columns {
    display: flex;
    gap: 1px;
    flex: 1;
    background: var(--border-color);  /* The gap color becomes the "border" */
}

.response-column {
    flex: 1;  /* Equal width distribution */
    transition: all var(--transition-base);  /* Smooth animations */
}

.response-column.hidden {
    flex: 0;
    width: 0;
    min-width: 0;
    opacity: 0;
    pointer-events: none;
}
```

When you toggle a model:
1. `App.toggleModel(model)` adds/removes the model from `state.enabledModels`
2. The column gets/loses the `.hidden` class
3. CSS transitions handle the animation
4. `updateGridColumns()` also sets `gridTemplateColumns = repeat(N, 1fr)` as a fallback

### 13.2 Default State

On load, only Ollama is enabled: `enabledModels: ['ollama']`. GPT-4 and Gemini columns have the `hidden` class in the HTML. Clicking their toggle buttons "pops" them into view.

### 13.3 Smart History Loading

When loading an old conversation, `switchToConversation()` scans the message history to auto-detect which models participated, then enables exactly those columns. This means if an old conversation only used Ollama, only the Ollama column appears. If it used all three, all three pop open.

---

## XIV. The Stop Generation Feature

### 14.1 UI Behavior

- The "Ask" and "Stop" buttons **swap** — when loading starts, Ask gets `.hidden` and Stop appears
- Stop button uses `animation: fadeInScale 0.2s` for a micro-animation on appearance
- Styled: black background, white border, white text. Hover: inverts to white background, black text

### 14.2 What `handleStop()` Does

```javascript
function handleStop() {
    Streaming.stopStream();        // Closes the EventSource connection
    setLoading(false);             // Swaps Stop → Ask button
    state.enabledModels.forEach(model => {
        hideSkeletons(model);      // Removes loading skeleton animations
        removeCursor(model);       // Removes the blinking typing cursor
        updateColumnStatus(model, 'Cancelled');  // Shows "Cancelled" in column header
    });
    Utils.showToast('Generation stopped', 'info');
}
```

### 14.3 Backend Behavior

When the frontend closes the `EventSource`, the backend's async generator simply stops being consumed. FastAPI/Starlette handles this gracefully — no server-side cleanup needed.

---

## XV. Complete Bug Log — Every Problem We Faced

### Bug #1: "Backend Not Reachable" When Opening index.html Directly

**Symptom**: Double-clicking `index.html` in File Explorer opened the page but showed "Backend not reachable."

**Root Cause**: The frontend was trying to make fetch requests to `http://localhost:8000`, but the backend server wasn't running. The user didn't know they needed to start the backend separately.

**Fix**: Guided the user to run `scripts\start_backend.bat` which activates the Python venv and starts uvicorn. Also added a startup health check toast notification.

---

### Bug #2: CORS Errors from File Protocol

**Symptom**: Even with the backend running, API calls failed with CORS errors when `index.html` was opened via `file:///` protocol.

**Root Cause**: The `file:///` origin doesn't match any of the configured CORS origins (`localhost:3000`, etc.).

**Fix**: Added `"*"` to the CORS origins list during development: `allow_origins=CORS_ORIGINS + ["*"]`.

---

### Bug #3: Ollama Trying to Use RAM Instead of GPU (The "Memory Trap")

**Symptom**: Error: `model requires more system memory (13.2 GiB) than is available (4.4 GiB) (status code: 500)`.

**Root Cause**: The `gpt-oss:20b` model was trying to load entirely into system RAM. On a Windows machine with 16GB RAM (but only ~4.4GB free), this was impossible. The 12GB GPU VRAM was sitting empty.

**Why It Happened**: Ollama defaults to CPU-only mode unless explicitly told to use GPU layers. The `ChatOllama` class wasn't passing GPU configuration.

**Fix**: Added three critical parameters to `get_ollama_model()`:
```python
num_gpu=35,       # Forces 35 transformer layers onto the GPU
num_ctx=2048,     # Reduces context window to save VRAM
keep_alive="10m", # Keeps model warm in VRAM
```

---

### Bug #4: OpenAI 429 Quota Exceeded

**Symptom**: `Error code: 429 - insufficient_quota. You exceeded your current quota, please check your plan and billing details.`

**Root Cause**: Aman was using a free-tier OpenAI API key with no billing set up.

**Resolution**: This wasn't a code bug — it's a billing limitation. Strategy shifted to make Ollama (free, local) the primary model and treat GPT-4/Gemini as optional.

---

### Bug #5: Gemini 404 Not Found

**Symptom**: `404 Not Found. models/gemini-1.5-flash is not found for API version v1beta`.

**Root Cause**: The code was initially configured to use `gemini-1.5-flash`, which requires specific API access. Switched to `gemini-pro` which is available on the free tier.

**Fix**: Changed model string in `gemini_model.py` from `gemini-1.5-flash` to `gemini-pro`.

---

### Bug #6: Blank History — Chat Switching Lost All Content

**Symptom**: When clicking between chats in the sidebar, both the current chat and the selected chat showed blank/empty content.

**Root Cause**: Two modules (`history.js` and `app.js`) were both trying to manage the UI update, creating a race condition. `History.renderConversation()` was clearing the UI, then `History.render()` was re-rendering the sidebar, which triggered another clear.

**Fix**: 
1. Created `App.switchToConversation(convId)` — a single, atomic function that handles the entire transition
2. Removed `renderConversation()` from `history.js` entirely
3. `History.select()` now just calls `await App.switchToConversation(convId)` — one line

---

### Bug #7: Streaming Responses Not Persisted to History

**Symptom**: After asking a question and getting a streamed response, switching chats and coming back showed an empty conversation (only the user's question, no assistant response).

**Root Cause**: The `ask_stream` endpoint in `main.py` was streaming tokens to the frontend but **never calling `add_response()`** to save the completed text to the JSON file. The non-streaming `/ask` endpoint had this logic, but `/ask/stream` didn't.

**Fix**: Added a `final_responses = {}` dictionary inside the `event_generator()` that accumulates tokens as they pass through. After the stream completes (before the 'complete' event), it iterates over `final_responses` and calls `add_response()` for each model.

Also fixed: Follow-up user questions in existing conversations weren't being saved. Added `add_user_message(conv_id, question)` to the streaming path.

---

### Bug #8: Follow-up Questions Not Saved in Streaming Mode

**Symptom**: In a multi-turn conversation via streaming, follow-up questions were lost. The conversation JSON only contained the initial user message.

**Root Cause**: The `ask_stream` endpoint checked `if conv_id:` to load chat history, but never called `add_user_message()` to save the new question.

**Fix**: Added `add_user_message(conv_id, question)` right after loading the existing chat history in the streaming path.

---

### Bug #9: Light Mode — Metrics Bar Invisible

**Symptom**: In light mode, the CPU/RAM/GPU/Disk numbers, labels, and progress bars were invisible — white text on white background.

**Root Cause**: The dark mode root variables set all metric colors to `#ffffff`. The light mode overrides in `dark-mode.css` didn't override these metric-specific colors, so they stayed white.

**Fix**: Added explicit overrides in `[data-theme="light"]`:
```css
--color-cpu: #000000;
--color-ram: #000000;
--color-gpu: #000000;
--color-disk: #000000;
--color-temp: #cc0000;
--bg-tertiary: #d8d8d8;  /* Darker bar backgrounds */
--text-muted: #555555;    /* Darker labels */
```
Also removed `opacity: 0.6` from the GPU name label inline style and replaced it with `color: var(--text-muted)`.

---

### Bug #10: Brain Emoji Everywhere — "Too Vibe Coded"

**Symptom**: A 🧠 emoji appeared in the browser tab (favicon), in the header logo, and the page title had extra dashes: "AI Council — Multi-Model AI Arena".

**Root Cause**: The initial design used brain emojis extensively. After the monochrome revamp, these felt out of place.

**Fix**: 
- Removed `<span class="logo-icon">🧠</span>` from the header
- Changed `<title>` from "AI Council — Multi-Model AI Arena" to "AI Council"
- Replaced the brain emoji favicon with an SVG "AI" text logo: black square background with white bold "AI" text

---

### Bug #11: Black Box Favicon

**Symptom**: After removing the brain emoji, the favicon was just a plain black square — looked wrong.

**Root Cause**: The first replacement was `<rect width='100' height='100' fill='black'/>` with no text.

**Fix**: Added white "AI" text to the SVG: `<text y='65' x='10' font-family='sans-serif' font-weight='bold' font-size='55' fill='white'>AI</text>`

---

### Bug #12: Light Mode Variables Accidentally Deleted

**Symptom**: After editing `dark-mode.css` to fix metrics visibility, some core light mode variables (`--bg-header`, `--text-primary`, `--text-secondary`, `--border-color`, etc.) were accidentally removed.

**Root Cause**: A replacement chunk in the CSS edit was too broad and consumed adjacent lines.

**Fix**: Re-added all missing variables in a follow-up edit.

---

### Bug #13: ngrok Not Installed — "Not Recognized as Internal or External Command"

**Symptom**: Running `scripts\start_ngrok.bat` printed: `'ngrok' is not recognized as an internal or external command, operable program or batch file.`

**Root Cause**: ngrok was never installed on the machine. The original script assumed ngrok was pre-installed and in the system PATH.

**Fix (Two Steps)**:
1. Installed ngrok via Windows Package Manager: `winget install ngrok.ngrok`
2. Rewrote `start_ngrok.bat` to include:
   - A version check that tells you to install if missing
   - Setup instructions for the free ngrok account and auth token
   - Usage instructions printed directly in the terminal

**Important**: ngrok requires a free account at `https://dashboard.ngrok.com/signup` and a one-time auth token setup: `ngrok config add-authtoken YOUR_TOKEN`

---

### Bug #14: ngrok Version Too Old — "ERR_NGROK_121"

**Symptom**: After installing ngrok via `winget` and adding the auth token, running `ngrok http 8000` returned: `ERROR: authentication failed: Your ngrok-agent version "3.3.1" is too old. The minimum supported agent version for your account is "3.20.0".`

**Root Cause**: `winget install ngrok.ngrok` installed v3.3.1, but ngrok's servers now require at least v3.20.0 for free-tier accounts.

**Fix**: Ran `ngrok update` using the full executable path, which self-updated to v3.37.6. Also updated `start_ngrok.bat` to use the full WinGet package path so it works without restarting the terminal.

---

### Bug #15: ngrok 404 — Frontend Not Served

**Symptom**: After getting ngrok running, visiting the public URL `https://xxx.ngrok-free.dev` in a browser showed `404 Not Found`.

**Root Cause**: FastAPI only serves API endpoints (`/health`, `/ask`, etc.). The frontend (`index.html`, CSS, JS) was a separate static files collection that wasn't being served by the backend.

**Fix (Two Parts)**:
1. **Backend**: Added `StaticFiles` mounting in `main.py` — serves `/css/*`, `/js/*`, and a root `/` route that returns `index.html` via `FileResponse`
2. **Frontend**: Added auto-detection in `api.js` — when the page is loaded from a non-localhost origin (like ngrok), it automatically uses that origin as the backend URL. No manual Settings change needed by remote users.

## XVI. Complete Feature Ledger

| # | Feature | Frontend | Backend | Description |
|:--|:--------|:---------|:--------|:------------|
| 1 | Battle Mode | `app.js` | `battle_chain.py` | Ask all enabled models simultaneously, see responses side by side |
| 2 | SSE Streaming | `streaming.js` | `streaming.py` | Real-time token-by-token display with typing cursor animation |
| 3 | RAG / Document Mode | `document-mode.js` | `rag_chain.py`, `chroma_manager.py` | Upload docs, ask questions grounded in document context |
| 4 | AI Judge | `app.js` (triggerJudge) | `judge_chain.py` | GPT-4o-mini scores all responses, picks winner with trophy 🏆 |
| 5 | System Metrics | `metrics-panel.js` | `system_metrics.py` | Live CPU, RAM, GPU VRAM, Disk monitoring with progress bars |
| 6 | Chat History | `history.js` | `history_manager.py` | Persistent JSON-based conversation storage, sidebar list, delete, export |
| 7 | History Switching | `app.js` (switchToConversation) | — | Smart model detection when loading old chats, auto-enables correct columns |
| 8 | Prompt Templates | `app.js` | `prompt_templates.py` | 6 pre-built prompt templates (Code Review, ELI5, Debug, Summarize, Translate, Essay) |
| 9 | Prompt History | `app.js` | — | Last 20 prompts saved to LocalStorage, shown as clickable chips below input |
| 10 | Model Toggles | `app.js` | — | Click GPT-4 / Gemini / Ollama buttons to show/hide columns dynamically |
| 11 | Dynamic Grid | `app.js`, `main.css` | — | Layout auto-adjusts from 1 to 3 columns based on enabled models |
| 12 | Theme Toggle | `app.js`, `dark-mode.css` | — | Dark/Light mode with full variable override system |
| 13 | Stop Generation | `app.js`, `streaming.js` | — | Cancel button that kills the SSE stream and resets UI instantly |
| 14 | Copy Response | `utils.js` | — | One-click copy any model's response to clipboard |
| 15 | Expand Response | `utils.js` | — | Fullscreen view of any model's response |
| 16 | Vote Response | `app.js` | `history_manager.py` | User can vote for the best response, saved to conversation JSON |
| 17 | Diff View | `utils.js` | — | Word-level diff comparison between two model responses |
| 18 | Response Formatting | `utils.js` | — | Markdown-to-HTML: code blocks, inline code, bold, italic, line breaks |
| 19 | Ollama Model Selector | `app.js` | `ollama_model.py` | Dropdown listing all locally installed Ollama models |
| 20 | System Prompt | `app.js` | via prompt injection | Custom system prompt that gets prepended to all model calls |
| 21 | Backend URL Config | `app.js`, `api.js` | — | Configurable backend URL saved to LocalStorage (for ngrok/remote) |
| 22 | Health Check | `app.js` | `/health` | Backend connectivity check with toast notification on load |
| 23 | File Upload (Drag & Drop) | `document-mode.js` | `/documents/upload` | Drag-and-drop or click-to-upload with 50MB limit |
| 24 | Document Management | `document-mode.js` | `/documents/list`, `/documents/{id}` | List uploaded docs with chunk counts, delete individual docs |
| 25 | Conversation Export | `history.js` | `/history/{id}/export` | Export conversations as JSON or formatted plain text |
| 26 | Toast Notifications | `utils.js` | — | Non-blocking notifications with 4 types: success, error, warning, info |
| 27 | Skeleton Loaders | `app.js`, `main.css` | — | Animated shimmer effect while waiting for responses |
| 28 | Typing Cursor | `app.js` | — | Blinking cursor that follows the last token during streaming |
| 29 | Auto-Resize Input | `app.js` | — | Textarea grows as you type, up to 200px max |
| 30 | Custom Scrollbar | `main.css` | — | Thin, monochrome scrollbar matching the design system |
| 31 | "hello Aman" Landing | `app.js`, `main.css` | — | Personalized full-screen intro with staggered animations |
| 32 | "AI" Favicon | `index.html` | — | SVG-based favicon with bold "AI" text on black background |
| 33 | ngrok Tunneling | `start_ngrok.bat` | — | Script to expose the backend for remote demo sharing |
| 34 | Model Testing | `test_models.py` | — | Diagnostic script that tests all 3 model connections |
| 35 | Per-Response Metrics | `utils.js`, `main.css` | `token_tracker.py` | Latency (⏱), Tokens (📊), TPS (⚡), Cost display in column footers |
| 36 | Frontend Static Serving | — | `main.py` (StaticFiles + FileResponse) | Backend serves frontend files at `/` so ngrok URL loads the full UI |
| 37 | Auto-detect ngrok URL | `api.js` (_detectBaseUrl) | — | Frontend auto-detects when loaded from a non-localhost origin and routes API calls accordingly |

---

## XVII. DevOps & Scripts

### `scripts/setup.bat` — One-Click Setup
1. Checks if Python is installed
2. Creates `backend/venv` virtual environment (if not exists)
3. Activates venv and installs all dependencies from `requirements.txt`
4. Copies `.env.example` → `.env` (if not exists) with a prompt to add API keys
5. Creates `backend/memory/conversations/` and `backend/vectordb/chroma_store/` directories

### `scripts/start_backend.bat` — Start Server
1. Checks if venv exists (tells you to run setup first if not)
2. Activates venv
3. Changes to `backend/` directory
4. Runs: `python -m uvicorn main:app --reload --port 8000 --host 0.0.0.0`
5. `--reload` enables hot-reload during development
6. `--host 0.0.0.0` allows access from other devices on the network

### `scripts/start_ngrok.bat` — Remote Demo
1. Checks if `ngrok` is installed (shows install instructions if not)
2. Prints a usage guide directly in the terminal (how to use the URL, how to configure Settings)
3. Runs `ngrok http 8000` to create a public HTTPS tunnel
4. The generated "Forwarding" HTTPS URL is what you share with others
5. Requires a free ngrok account and one-time auth token setup:
   - Sign up: `https://dashboard.ngrok.com/signup`
   - Auth: `ngrok config add-authtoken YOUR_TOKEN`
6. To use it: paste the ngrok URL into AI Council → Settings → Backend URL → Save

### `scripts/test_models.py` — Diagnostics
1. Tests Ollama: health check, list models, send test question
2. Tests OpenAI: config check, send test question
3. Tests Gemini: config check, send test question
4. Reports response times for each model
5. Useful for debugging when a model isn't responding

---

## XVIII. Configuration & Environment Variables

### `.env` File (`backend/.env`)

```bash
OPENAI_API_KEY=sk-...           # OpenAI API key for GPT-4o-mini and Judge
GOOGLE_API_KEY=AIza...          # Google API key for Gemini Pro
OLLAMA_BASE_URL=http://localhost:11434  # Ollama server address
OLLAMA_DEFAULT_MODEL=gpt-oss:20b       # Default local model
BACKEND_PORT=8000                       # FastAPI port
CORS_ORIGINS=http://localhost:3000,...   # Allowed CORS origins
CONVERSATIONS_DIR=./memory/conversations  # Chat history location
CHROMA_DB_DIR=./vectordb/chroma_store     # Vector DB location
```

### `config.py` Constants

| Constant | Default | Purpose |
|:---------|:--------|:--------|
| `MAX_HISTORY_MESSAGES` | 6 | Number of past messages included in prompt context |
| `CHROMA_CHUNK_SIZE` | 500 | Characters per document chunk |
| `CHROMA_CHUNK_OVERLAP` | 50 | Overlap between chunks (ensures no context is lost at boundaries) |
| `CHROMA_TOP_K` | 5 | Number of chunks retrieved per RAG query |

### Model Pricing (`config.py`)

| Model | Input (per 1M tokens) | Output (per 1M tokens) |
|:------|:---------------------|:----------------------|
| GPT-4o-mini | $0.15 | $0.60 |
| Gemini Pro | $0.075 | $0.30 |
| Ollama | $0.00 | $0.00 |

---

## XIX. Security Considerations

1. **XSS Prevention**: Every token received via streaming is passed through `Utils.escapeHtml()` before being rendered. This prevents malicious code injection from model outputs.
2. **API Keys**: Stored in `.env` (gitignored), never sent to the frontend. The frontend only talks to *your own* backend.
3. **File Upload Validation**: Only `.pdf`, `.txt`, `.md`, `.csv` extensions are accepted. Max file size: 50MB. Files are saved to `tempfile` and deleted after processing.
4. **CORS**: Configured to allow specific origins. The wildcard `"*"` should be removed in production.
5. **No Authentication**: The app has no login system. It's designed for local/personal use only.
6. **LocalStorage**: Theme, prompt history, and backend URL are stored in the browser. No sensitive data is stored client-side.

---

## XX. How to Run the Project

### Prerequisites
- Python 3.10+
- NVIDIA GPU with 12GB+ VRAM (for Ollama)
- Ollama installed and running (`ollama serve`)
- A model pulled in Ollama (`ollama pull gpt-oss:20b`)

### Step-by-Step

```bash
# 1. Clone/navigate to the project
cd "C:\ASAP Job Prep\Lang Chain Project\ai-council"

# 2. Run setup (creates venv, installs deps, creates .env)
scripts\setup.bat

# 3. Edit backend\.env with your API keys (optional for GPT/Gemini)

# 4. Start Ollama in a separate terminal
ollama serve

# 5. Start the backend
scripts\start_backend.bat

# 6. Open the frontend
# Open frontend\index.html in your browser
# OR use a local server for better compatibility
```

### Verify Everything Works
```bash
# Run the model test script
python scripts\test_models.py
```

### API Documentation
Once the backend is running, visit `http://localhost:8000/docs` for the auto-generated Swagger UI with all 20 endpoints.

---

> **This document represents the complete, exhaustive technical record of the AI Council project — every file audited, every bug documented, every technology cataloged, every feature mapped.**

