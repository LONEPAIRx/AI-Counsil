# AI Council — Complete Project Specification
### Build Brief for AI Coding Assistant

---

## ⚠️ CRITICAL CLARIFICATION: Ollama + Vercel Problem

Before anything else — this is the most important architectural decision:

**The Problem:**  
Ollama runs on your **local machine**. Vercel is a cloud server. A website hosted on Vercel cannot reach your local Ollama because your machine is not publicly accessible on the internet.

**The Solution we are using:**  
- The **frontend** (HTML/CSS/JS) is hosted on Vercel — this is fine.
- The **backend** (Python + FastAPI) runs **on your local machine**.
- When YOU use the app, the frontend talks to your local backend. Ollama works perfectly.
- When showing to others (demo), you expose the local backend temporarily using **ngrok** (a free tunneling tool) — one command, gives you a public URL for your machine.
- Later, if you want to fully cloud-host (without needing your machine on), you deploy the backend to Railway or Render and simply remove Ollama from that version.

**This is the correct, professional approach. Do not try to make Ollama work directly from Vercel — it is impossible.**

---

## What is Streaming (Token-by-Token)?

Normally an LLM generates the entire response, then sends it all at once — you stare at a blank screen, then text appears instantly.

**Streaming** means the LLM sends each word/token as it is generated, in real time — exactly like ChatGPT's typing effect. This makes the app feel alive and fast even if the model is slow.

In LangChain, streaming is enabled with one flag: `streaming=True`. The backend sends chunks via **Server-Sent Events (SSE)** and the frontend JavaScript appends each chunk to the UI as it arrives.

---

## RAG / Vector Database — What It Is and You Are Correct

**Your understanding is exactly right.** Here is the full explanation:

A Vector Database stores documents as mathematical representations of meaning (called embeddings). When you ask a question, it finds the most relevant chunks from the stored documents and sends them to the LLM as extra context. The LLM then answers based on both its training AND your documents.

**The key insight you got right:** If you store football PDFs and ask about cricket, it will either hallucinate or say "I don't know from the provided documents." The vector database only knows what you put in it.

**How we solve this in the project:**  
Document Mode is an optional mode the user activates manually. The user uploads their own PDFs/text files directly in the UI. Those files get stored in ChromaDB (local vector database on your machine). When Document Mode is active, all models answer based on those uploaded files. When it is off, models answer from their general training.

**This makes complete sense** — you control what documents are loaded. For example:
- Upload your college notes → ask questions, all 3 models answer from them
- Upload a research paper → compare how GPT-4 vs Gemini vs Llama summarize it
- Upload your resume → ask "what jobs suit me" — all 3 models respond based on your actual resume

---

## Project Name: AI Council

**One-line description:** Ask any question or task, watch GPT-4, Gemini, and your local Ollama model answer simultaneously, compare side by side, see scores, metrics, system stats, and token usage — all in one app.

---

## Full Tech Stack

| Layer | Technology | Why |
|-------|-----------|-----|
| Frontend | HTML + CSS + Vanilla JS | Simple, hostable on Vercel |
| Backend | Python + FastAPI | Fast, async, perfect for streaming |
| LangChain | Python (langchain, langchain-community) | LLM orchestration |
| GPT-4 | OpenAI API | Cloud model 1 |
| Gemini | Google Generative AI API | Cloud model 2 |
| Local LLM | Ollama (running locally) | Local model — any model you install |
| Vector DB | ChromaDB (local) | Document mode RAG pipeline |
| Embeddings | sentence-transformers (local, free) | Convert text to vectors |
| Streaming | Server-Sent Events (SSE) | Token-by-token response |
| System Metrics | psutil + GPUtil (Python libraries) | CPU, RAM, GPU, Temperature |
| Memory/History | JSON files on local disk | Persistent chat history |
| Hosting (Frontend) | Vercel | Free static hosting |
| Local Tunnel (Demo) | ngrok | Expose local backend temporarily |

---

## Features List

### Core Features
1. **Multi-Model Battle Mode** — Ask one question, all 3 models answer simultaneously in parallel
2. **Side-by-Side Comparison** — Three columns on the UI, one per model
3. **Streaming Responses** — Each model types out its answer token by token live
4. **Model Toggle** — Enable/disable any model before asking (e.g. ask only GPT-4 and Ollama)
5. **Switch Ollama Model** — Dropdown to select which local model (llama3, mistral, phi3 etc.)

### Scoring & Metrics Panel (Per Response)
6. **Response Time** — How many seconds each model took to complete
7. **Tokens Used** — Input tokens + output tokens for each model
8. **Tokens Per Second** — Speed metric (output tokens / time)
9. **Estimated Cost** — Calculated from OpenAI/Gemini pricing per token (Ollama = $0.00)
10. **AI Judge Score** — A fourth LangChain call that scores each answer 1-10 with explanation
11. **User Vote** — You click thumbs up on the best answer, stored in history

### System Monitoring Panel (Live, updates every 2 seconds)
12. **CPU Usage %** — Per-core and overall
13. **RAM Usage** — Used / Total in GB
14. **GPU VRAM Usage** — Used / Total in GB (if GPU present, via GPUtil)
15. **GPU Temperature** — In Celsius
16. **CPU Temperature** — In Celsius (via psutil sensors)
17. **GPU Utilization %** — How hard your GPU is working
18. **Disk Usage** — Just for awareness

### Document Mode (RAG)
19. **File Upload UI** — Drag and drop PDFs or text files
20. **Document Store** — Files split into chunks, embedded, stored in local ChromaDB
21. **RAG Toggle** — Switch between "General Knowledge" and "My Documents" mode
22. **Source Citations** — Model shows which chunk from which document it used
23. **Document Manager** — List of uploaded docs, ability to delete them

### Memory & History
24. **Persistent Chat History** — Every conversation saved to JSON on your machine
25. **History Sidebar** — Browse and reload past conversations
26. **Context Window** — Last N messages automatically injected into new prompts
27. **Export History** — Download conversation as JSON or plain text

### Prompt Tools
28. **Prompt Templates** — Pre-built prompts for: Code Review, Essay Writing, Explain Like I'm 5, Debug This, Summarize, Translate
29. **System Prompt Editor** — Set a custom system prompt that all models receive
30. **Prompt History** — See your last 20 prompts as quick-reload chips

### UI / UX
31. **Dark/Light Mode** — Toggle in header
32. **Copy Button** — Each response has a copy-to-clipboard button
33. **Expand View** — Click a model's response to fullscreen it
34. **Diff View** — Highlight differences between model responses (text diff)
35. **Model Info Cards** — Click on a model name to see specs, context length, cost per token

---

## Folder Structure

```
ai-council/
│
├── backend/                        # Python FastAPI backend (runs locally)
│   ├── main.py                     # FastAPI app entry point, all routes defined here
│   ├── requirements.txt            # All Python dependencies
│   ├── .env                        # API keys (NEVER commit this file)
│   ├── .env.example                # Template showing what keys are needed
│   │
│   ├── models/                     # LLM connection files
│   │   ├── openai_model.py         # GPT-4 LangChain setup + streaming
│   │   ├── gemini_model.py         # Gemini LangChain setup + streaming
│   │   ├── ollama_model.py         # Ollama LangChain setup + streaming
│   │   └── model_registry.py      # Central dict of all available models
│   │
│   ├── chains/                     # LangChain chain definitions
│   │   ├── battle_chain.py         # Runs all models in parallel for Battle Mode
│   │   ├── judge_chain.py          # The "AI Judge" that scores 3 answers
│   │   ├── rag_chain.py            # RAG pipeline chain for Document Mode
│   │   └── prompt_templates.py    # All LangChain PromptTemplate definitions
│   │
│   ├── memory/                     # Chat history and persistence
│   │   ├── history_manager.py      # Save/load/list conversation history (JSON)
│   │   └── conversations/          # Folder where JSON conversation files are saved
│   │
│   ├── vectordb/                   # ChromaDB and RAG logic
│   │   ├── chroma_manager.py       # Initialize ChromaDB, add docs, query docs
│   │   ├── embedder.py             # Sentence-transformer embedding function
│   │   └── chroma_store/          # ChromaDB data lives here (auto-created)
│   │
│   ├── metrics/                    # System monitoring
│   │   ├── system_metrics.py       # CPU, RAM, GPU, Temp using psutil + GPUtil
│   │   └── token_tracker.py       # Track tokens, time, cost per model per request
│   │
│   └── utils/                      # Helper utilities
│       ├── streaming.py            # SSE streaming helper functions
│       ├── cost_calculator.py      # Token cost calculation per model
│       └── config.py               # App configuration constants
│
├── frontend/                       # Pure HTML/CSS/JS (deployed to Vercel)
│   ├── index.html                  # Main app page
│   ├── vercel.json                 # Vercel deployment config
│   │
│   ├── css/
│   │   ├── main.css               # Core layout and variables
│   │   ├── components.css         # Buttons, cards, inputs, chips
│   │   ├── models.css             # Three-column model comparison layout
│   │   ├── metrics.css            # System metrics panel styles
│   │   └── dark-mode.css          # Dark mode overrides
│   │
│   ├── js/
│   │   ├── app.js                 # Main app init, event listeners, state
│   │   ├── api.js                 # All fetch calls to the backend
│   │   ├── streaming.js           # Handle SSE stream and update UI
│   │   ├── metrics-panel.js       # Poll system metrics, update gauges
│   │   ├── history.js             # Load/display/manage chat history
│   │   ├── document-mode.js       # File upload, RAG toggle, doc manager
│   │   └── utils.js               # Shared helpers (copy, diff, format)
│   │
│   └── assets/
│       ├── icons/                 # SVG icons
│       └── fonts/                 # Any custom fonts
│
├── scripts/                        # Utility scripts (not part of the app)
│   ├── setup.sh                   # One-command setup: install deps, create .env
│   ├── start_backend.sh           # Start the FastAPI server
│   ├── start_ngrok.sh             # Start ngrok tunnel for demo sharing
│   └── test_models.py             # Quick test to verify all 3 models respond
│
└── README.md                       # Setup guide, how to run, how to deploy
```

---

## Backend API Endpoints

All endpoints are in `backend/main.py`. FastAPI auto-generates docs at `http://localhost:8000/docs`.

```
POST   /ask                    — Ask all enabled models (streaming SSE response)
POST   /ask/single             — Ask one specific model
POST   /judge                  — Get AI judge scores for 3 given responses
GET    /models                 — List available models and their status
GET    /models/ollama/list     — List locally installed Ollama models
POST   /documents/upload       — Upload PDF or text file to ChromaDB
GET    /documents/list         — List all documents in ChromaDB
DELETE /documents/{doc_id}     — Remove a document from ChromaDB
POST   /ask/rag                — Ask all models in Document Mode (uses ChromaDB)
GET    /history                — List all saved conversations
GET    /history/{id}           — Get a specific conversation
DELETE /history/{id}           — Delete a conversation
GET    /metrics/system         — Get current CPU, RAM, GPU stats (called every 2s)
GET    /health                 — Simple health check endpoint
```

---

## System Metrics Details

The metrics panel in the UI updates every 2 seconds by polling `GET /metrics/system`.

**What `backend/metrics/system_metrics.py` returns:**

```json
{
  "cpu": {
    "usage_percent": 34.2,
    "per_core": [28.0, 41.0, 30.0, 38.0],
    "temperature_celsius": 67.0,
    "frequency_mhz": 3800
  },
  "ram": {
    "used_gb": 11.4,
    "total_gb": 32.0,
    "percent": 35.6
  },
  "gpu": {
    "available": true,
    "name": "NVIDIA RTX 3060",
    "vram_used_gb": 4.2,
    "vram_total_gb": 12.0,
    "vram_percent": 35.0,
    "gpu_utilization_percent": 62.0,
    "temperature_celsius": 71.0
  },
  "disk": {
    "used_gb": 234.0,
    "total_gb": 512.0,
    "percent": 45.7
  }
}
```

**Libraries used:**
- `psutil` — CPU, RAM, disk, CPU temperature (psutil.sensors_temperatures())
- `GPUtil` — NVIDIA GPU VRAM, utilization, temperature
- For AMD GPUs: use `pyamdgpuinfo` as fallback if GPUtil returns nothing

---

## Per-Request Token Metrics

`backend/metrics/token_tracker.py` captures these for every model response:

```json
{
  "model": "gpt-4o",
  "input_tokens": 120,
  "output_tokens": 380,
  "total_tokens": 500,
  "time_to_first_token_ms": 342,
  "total_response_time_seconds": 6.8,
  "tokens_per_second": 55.9,
  "estimated_cost_usd": 0.0075
}
```

**Cost Calculation (in `backend/utils/cost_calculator.py`):**

```
GPT-4o:     $2.50 per 1M input tokens,  $10.00 per 1M output tokens
Gemini Pro: $0.35 per 1M input tokens,   $1.05 per 1M output tokens
Ollama:     $0.00 (always free, runs locally)
```

This is shown in the UI as a live cost ticker per response.

---

## AI Judge Scoring System (`backend/chains/judge_chain.py`)

After all models respond, a separate LangChain call (using GPT-4o-mini to keep it cheap) evaluates all 3 answers.

**Input to judge:**
- The original question
- Response from Model A (GPT-4)
- Response from Model B (Gemini)
- Response from Model C (Ollama)

**Output (JSON):**
```json
{
  "scores": {
    "gpt4": { "score": 8, "reason": "Accurate and detailed but slightly verbose" },
    "gemini": { "score": 7, "reason": "Good points but missed one key aspect" },
    "ollama": { "score": 6, "reason": "Correct overall, less nuanced than cloud models" }
  },
  "winner": "gpt4",
  "summary": "GPT-4 provided the most complete answer with clear structure."
}
```

The user also has their own vote button — this is stored separately in history.

---

## Memory System (`backend/memory/history_manager.py`)

Every conversation is saved as a JSON file in `backend/memory/conversations/`.

**File format:** `conversation_{timestamp}_{short_title}.json`

**Contents:**
```json
{
  "id": "conv_1710234567",
  "title": "Explain quantum entanglement",
  "created_at": "2024-03-12T14:30:00",
  "messages": [
    {
      "role": "user",
      "content": "Explain quantum entanglement simply",
      "timestamp": "2024-03-12T14:30:00"
    },
    {
      "role": "assistant",
      "model": "gpt4",
      "content": "...",
      "tokens": 380,
      "time_seconds": 6.8,
      "timestamp": "2024-03-12T14:30:08"
    }
  ]
}
```

When starting a new question, the last 6 messages from the current conversation are automatically included as context for all models. This is the "memory" — models remember what was said earlier in the session.

---

## RAG / Document Mode Pipeline (`backend/vectordb/`)

### Step-by-step flow:

1. **User uploads a PDF** via the frontend drag-and-drop area
2. `POST /documents/upload` receives the file
3. `chroma_manager.py` uses LangChain's `PyPDFLoader` to extract text
4. Text is split into chunks of ~500 characters with 50-character overlap using `RecursiveCharacterTextSplitter`
5. Each chunk is converted to an embedding vector using `sentence-transformers/all-MiniLM-L6-v2` (free, runs locally)
6. Vectors + text chunks are stored in ChromaDB on disk
7. When user asks a question in Document Mode:
   - The question is also embedded into a vector
   - ChromaDB finds the top 5 most semantically similar chunks
   - These chunks are injected into the LangChain prompt as context
   - All 3 models answer based on this context
   - Each response shows which source file and chunk was used

**Why sentence-transformers and not OpenAI embeddings?**  
OpenAI embeddings cost money per embedding call. sentence-transformers runs 100% locally and free. For most use cases the quality is more than good enough.

---

## LangChain Prompt Templates (`backend/chains/prompt_templates.py`)

```python
# Battle mode prompt — sent to all 3 models
BATTLE_PROMPT = PromptTemplate(
    input_variables=["chat_history", "question"],
    template="""
You are a helpful, accurate, and concise assistant.

Previous conversation:
{chat_history}

User question: {question}

Provide a clear, well-structured answer.
"""
)

# RAG prompt — used in Document Mode
RAG_PROMPT = PromptTemplate(
    input_variables=["context", "chat_history", "question"],
    template="""
Answer the question using ONLY the provided document context below.
If the answer is not in the context, say "This information is not in the provided documents."

Document context:
{context}

Previous conversation:
{chat_history}

Question: {question}

Answer (cite which document/section you used):
"""
)

# Judge prompt — evaluates 3 responses
JUDGE_PROMPT = PromptTemplate(
    input_variables=["question", "response_a", "response_b", "response_c"],
    template="""
You are an impartial judge evaluating three AI responses to the same question.

Question: {question}

Response A (GPT-4): {response_a}
Response B (Gemini): {response_b}  
Response C (Local Ollama): {response_c}

Score each response from 1-10 on: accuracy, clarity, completeness, and conciseness.
Return ONLY valid JSON in this exact format:
{{"scores": {{"gpt4": {{"score": X, "reason": "..."}}, "gemini": {{"score": X, "reason": "..."}}, "ollama": {{"score": X, "reason": "..."}}}}, "winner": "model_name", "summary": "..."}}
"""
)
```

---

## Streaming Implementation

### Backend (FastAPI SSE)

In `backend/utils/streaming.py`:
- Each model runs in a separate async task
- As tokens arrive, they are immediately sent as SSE events tagged with the model name
- Event format: `data: {"model": "gpt4", "token": "hello", "done": false}\n\n`
- When complete: `data: {"model": "gpt4", "token": "", "done": true, "metrics": {...}}\n\n`

### Frontend (`frontend/js/streaming.js`)

```javascript
const eventSource = new EventSource('/ask?...');
eventSource.onmessage = (event) => {
  const data = JSON.parse(event.data);
  if (!data.done) {
    appendToken(data.model, data.token);  // Appends to correct model column
  } else {
    updateMetrics(data.model, data.metrics);  // Update token count, time, cost
    eventSource.close();
  }
};
```

---

## UI Layout Description

```
┌─────────────────────────────────────────────────────────────────┐
│  🧠 AI Council        [Battle] [Document] [Chat]    [⚙] [🌙]   │
├─────────────────────────────────────────────────────────────────┤
│  SYSTEM METRICS BAR                                              │
│  CPU: 34% ■■■□□  RAM: 11.4/32GB ■□□□□  GPU: 62% ■■■□□ 71°C    │
├──────────┬──────────────────────────────────────────────────────┤
│ HISTORY  │  PROMPT INPUT AREA                                   │
│          │  ┌────────────────────────────────────────────────┐  │
│ > Conv 1 │  │ Ask anything...                          [▶ Ask]│  │
│ > Conv 2 │  └────────────────────────────────────────────────┘  │
│ > Conv 3 │  [Templates ▼]  [📎 Upload Doc]  [RAG: OFF ◉]       │
│          ├──────────────────┬─────────────────┬────────────────┤
│          │  GPT-4o          │  Gemini Pro      │  Ollama/Llama3 │
│          │  ─────────────── │  ─────────────── │  ────────────  │
│          │  [response here  │  [response here  │  [response...  │
│          │   types live...] │   types live...] │   types live.] │
│          │                  │                  │                │
│          │  ⏱ 6.8s  💰$0.01│  ⏱ 4.2s  💰$0.00│  ⏱ 12s  💰$0  │
│          │  📊 500 tokens   │  📊 410 tokens   │  📊 380 tokens │
│          │  Score: 8/10 ⭐  │  Score: 7/10 ⭐  │  Score: 6/10 ⭐│
│          │  [👍] [📋] [⛶]  │  [👍] [📋] [⛶]  │  [👍] [📋] [⛶]│
│          ├──────────────────┴─────────────────┴────────────────┤
│          │  🏆 JUDGE: GPT-4o wins — most complete and accurate  │
└──────────┴─────────────────────────────────────────────────────┘
```

**UI Buttons per model column:**
- 👍 Vote this as best answer (saved to history)
- 📋 Copy response to clipboard
- ⛶ Expand to fullscreen
- 🔄 Regenerate just this model's response

**System Metrics Bar** (top, always visible):
- CPU usage bar + percentage + temperature
- RAM used/total
- GPU utilization + VRAM used/total + GPU temperature
- All values update every 2 seconds via polling

---

## Build Order (Chunk by Chunk)

Build in this exact order. Each step is independently testable before moving on.

### Chunk 1 — Project Skeleton
- Create the full folder structure as defined above
- `backend/main.py` with FastAPI running at localhost:8000
- `GET /health` returns `{"status": "ok"}`
- `frontend/index.html` with placeholder three-column layout
- `scripts/setup.sh` that installs all Python deps and creates `.env` from `.env.example`
- Test: open browser, three empty columns visible, /health returns ok

### Chunk 2 — Single Model Connection (Ollama First)
- `backend/models/ollama_model.py` — connect to local Ollama via LangChain ChatOllama
- `POST /ask/single` endpoint — takes `{model: "ollama", question: "..."}`, returns text
- `GET /models/ollama/list` — lists all locally installed Ollama models
- Basic frontend input box that calls `/ask/single` and shows response
- Test: type a question, Ollama responds in the UI

### Chunk 3 — Add Cloud Models
- `backend/models/openai_model.py` — GPT-4o via LangChain ChatOpenAI
- `backend/models/gemini_model.py` — Gemini via LangChain ChatGoogleGenerativeAI
- `backend/models/model_registry.py` — dict mapping model names to instances
- Update `/ask/single` to support all three models
- `.env` file: add OPENAI_API_KEY and GOOGLE_API_KEY fields
- Test: call /ask/single with each model name, all three respond

### Chunk 4 — Battle Mode (All 3 Parallel, No Streaming Yet)
- `backend/chains/battle_chain.py` — uses asyncio.gather to call all 3 models simultaneously
- `POST /ask` endpoint — returns all 3 responses in one JSON response
- Frontend updates all 3 columns simultaneously when response arrives
- `backend/chains/prompt_templates.py` — add BATTLE_PROMPT template
- Test: ask one question, see 3 answers in 3 columns

### Chunk 5 — Streaming
- Update all three model connections to use `streaming=True`
- `backend/utils/streaming.py` — SSE helper that tags each token with model name
- Update `POST /ask` to return a streaming SSE response
- `frontend/js/streaming.js` — EventSource client that appends tokens to correct column live
- Test: tokens appear one by one in each column simultaneously

### Chunk 6 — Token Metrics and Cost
- `backend/metrics/token_tracker.py` — capture start time, end time, token counts
- `backend/utils/cost_calculator.py` — cost per token for each model
- Update SSE stream to send a final metrics event when each model finishes
- `frontend/js/app.js` — update metrics row (time, tokens, cost) when final event arrives
- Test: metrics row shows accurate numbers after each response

### Chunk 7 — AI Judge
- `backend/chains/judge_chain.py` — LangChain chain using GPT-4o-mini to score 3 responses
- `POST /judge` endpoint — takes `{question, gpt4_response, gemini_response, ollama_response}`
- Auto-called after all 3 responses complete (client triggers it)
- Frontend displays judge scores and winner banner
- Test: scores appear below each column after responses finish

### Chunk 8 — System Metrics Panel
- `backend/metrics/system_metrics.py` — psutil + GPUtil data collection
- `GET /metrics/system` endpoint
- `frontend/js/metrics-panel.js` — polls every 2 seconds, updates progress bars and numbers
- Build the metrics bar UI with animated progress bars
- Handle case where GPU is not available (hide GPU section gracefully)
- Test: CPU/RAM numbers update live, GPU shows if present

### Chunk 9 — Memory and Chat History
- `backend/memory/history_manager.py` — save/load/list conversations as JSON files
- `POST /ask` automatically saves each exchange to current conversation file
- History sidebar in frontend — list past conversations, click to reload
- Last 6 messages injected as `chat_history` into all prompts
- `GET /history`, `GET /history/{id}`, `DELETE /history/{id}` endpoints
- Test: ask 3 questions, close and reopen app, history is still there

### Chunk 10 — Document Mode (RAG)
- Install: `pip install chromadb sentence-transformers pypdf langchain-community`
- `backend/vectordb/embedder.py` — local sentence-transformer embedding function
- `backend/vectordb/chroma_manager.py` — init ChromaDB, add documents, query similar chunks
- `POST /documents/upload` — receive file, chunk it, embed it, store in ChromaDB
- `GET /documents/list` — list stored documents
- `DELETE /documents/{id}` — remove document
- `backend/chains/rag_chain.py` — RAG pipeline using ChromaDB retriever
- `POST /ask/rag` — calls RAG chain, returns responses with source citations
- Frontend: file upload drag-drop area, document list panel, RAG toggle button
- Test: upload a PDF, enable RAG mode, ask a question from the PDF content

### Chunk 11 — Prompt Templates
- `backend/chains/prompt_templates.py` — pre-built templates (Code Review, ELI5, Debug, Summarize, Translate)
- `GET /templates` endpoint
- Frontend: Templates dropdown, click to pre-fill input
- System prompt editor in settings panel
- Test: select Code Review template, paste code, get structured review from all 3 models

### Chunk 12 — Polish and Frontend Completion
- Dark/Light mode toggle with localStorage preference
- Diff view button — highlights where model responses differ
- Expand to fullscreen for each model column
- User vote (👍) stored in conversation history JSON
- Copy button on each response
- Ollama model selector dropdown
- Responsive layout for smaller screens
- Loading skeletons while models are responding
- Error handling UI (show red banner if a model fails or API key is invalid)

### Chunk 13 — Setup Scripts and Deployment
- `scripts/setup.sh` — installs Python deps, npm deps, creates .env template, checks Ollama is running
- `scripts/start_backend.sh` — uvicorn main:app --reload --port 8000
- `scripts/start_ngrok.sh` — ngrok http 8000 (for sharing demo)
- `scripts/test_models.py` — sends "Hello" to all 3 models and prints responses with latency
- `frontend/vercel.json` — config to deploy frontend, pointing API calls to localhost (or ngrok URL via env var)
- `README.md` — full setup guide: install Python, Ollama, get API keys, run setup.sh

---

## Environment Variables (`.env`)

```
# AI Council — Environment Variables
# Copy this file to .env and fill in your keys

OPENAI_API_KEY=sk-...
GOOGLE_API_KEY=AIza...

# Ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_DEFAULT_MODEL=llama3

# App
BACKEND_PORT=8000
CORS_ORIGINS=http://localhost:3000,https://your-app.vercel.app

# History
CONVERSATIONS_DIR=./memory/conversations

# ChromaDB
CHROMA_DB_DIR=./vectordb/chroma_store
```

---

## Python Dependencies (`backend/requirements.txt`)

```
fastapi==0.111.0
uvicorn[standard]==0.29.0
python-multipart==0.0.9
python-dotenv==1.0.1
sse-starlette==2.1.0

# LangChain core
langchain==0.2.0
langchain-community==0.2.0
langchain-openai==0.1.8
langchain-google-genai==1.0.6
langchain-ollama==0.1.1

# Vector DB and RAG
chromadb==0.5.0
sentence-transformers==3.0.0
pypdf==4.2.0

# System metrics
psutil==5.9.8
GPUtil==1.4.0
pyamdgpuinfo==2.1.6

# Utilities
tiktoken==0.7.0
pydantic==2.7.1
```

---

## Important Notes for the Coder

1. **Never commit the `.env` file.** Add `.env` to `.gitignore` immediately.
2. **All LangChain model calls must be async** — use `ainvoke()` not `invoke()` — so FastAPI does not block while waiting for model responses.
3. **The GPU metrics section must be wrapped in try/except** — not all machines have NVIDIA GPUs, and GPUtil will throw if no GPU is present. Show a "No GPU detected" message gracefully.
4. **ChromaDB persist_directory must be set** — by default ChromaDB is in-memory only and loses all data on restart. Always initialize with `persist_directory=CHROMA_DB_DIR`.
5. **CORS must be enabled on FastAPI** — the frontend on a different origin (Vercel) will be blocked without it. Use `fastapi.middleware.cors.CORSMiddleware`.
6. **Ollama must be running before starting the backend** — add a startup check in `main.py` that pings `http://localhost:11434/api/tags` and logs a warning if Ollama is not reachable, but does NOT crash the server.
7. **Use `asyncio.gather`** for parallel model calls in battle_chain.py — this is what makes all 3 models run simultaneously instead of one after another.
8. **Streaming must handle partial JSON** — SSE chunks can split across network packets, make sure the frontend buffers and only parses complete JSON lines.
9. **Token counting for non-OpenAI models** — Gemini returns token counts in the response metadata. Ollama via LangChain also exposes them. GPT-4 uses the `tiktoken` library for accurate counting.
10. **For the Vercel deployment** — the frontend JS must read the backend URL from a config variable so it can easily be switched between `localhost:8000` (local dev) and an ngrok/cloud URL (demo/prod).

---

## Quick Start (After Building)

```bash
# 1. Install everything
cd ai-council
bash scripts/setup.sh

# 2. Add your API keys
nano backend/.env

# 3. Make sure Ollama is running with a model
ollama run llama3

# 4. Start the backend
bash scripts/start_backend.sh

# 5. Open the frontend
open frontend/index.html
# OR serve it locally:
cd frontend && python -m http.server 3000

# 6. To share with others (demo)
bash scripts/start_ngrok.sh
# Update VITE_BACKEND_URL in frontend to the ngrok URL shown
```

---

*End of AI Council Project Specification*  
*Total estimated build time: 2 weeks for full feature set, 3–4 days for Chunks 1–8 (working MVP)*
