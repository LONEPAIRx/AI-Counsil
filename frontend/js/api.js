/**
 * AI Council — API Module
 * All fetch calls to the FastAPI backend.
 */

const API = (() => {
    // Backend URL — auto-detects ngrok/remote deployments
    // If the page is served from a non-localhost origin (e.g., ngrok), use that as the backend URL.
    // Otherwise, fall back to localStorage setting or localhost:8000.
    function _detectBaseUrl() {
        const saved = localStorage.getItem('ai_council_backend_url');
        if (saved) return saved;
        const origin = window.location.origin;
        if (origin && !origin.includes('localhost') && !origin.includes('127.0.0.1') && !origin.startsWith('file')) {
            return origin; // ngrok or remote server — API is on the same host
        }
        return 'http://localhost:8000';
    }
    const BASE_URL = _detectBaseUrl();

    function setBaseUrl(url) {
        localStorage.setItem('ai_council_backend_url', url);
    }

    function getBaseUrl() {
        return BASE_URL;
    }

    // --- Generic fetch wrapper ---
    async function request(endpoint, options = {}) {
        const url = `${BASE_URL}${endpoint}`;
        const defaults = {
            headers: { 'Content-Type': 'application/json' },
        };
        const config = { ...defaults, ...options };
        
        try {
            const response = await fetch(url, config);
            if (!response.ok) {
                const error = await response.json().catch(() => ({ detail: response.statusText }));
                throw new Error(error.detail || `HTTP ${response.status}`);
            }
            return await response.json();
        } catch (err) {
            if (err.message === 'Failed to fetch') {
                throw new Error('Cannot connect to backend. Is the server running?');
            }
            throw err;
        }
    }

    // --- Health ---
    async function healthCheck() {
        return request('/health');
    }

    // --- Models ---
    async function getModels() {
        return request('/models');
    }

    async function getOllamaModels() {
        return request('/models/ollama/list');
    }

    async function getModelInfo(modelName) {
        return request(`/models/info/${modelName}`);
    }

    // --- Ask (Non-Streaming) ---
    async function askBattle(question, enabledModels, conversationId = null, systemPrompt = null, ollamaModel = null) {
        return request('/ask', {
            method: 'POST',
            body: JSON.stringify({
                question,
                enabled_models: enabledModels,
                conversation_id: conversationId,
                system_prompt: systemPrompt,
                ollama_model: ollamaModel,
            }),
        });
    }

    async function askSingle(model, question, conversationId = null, systemPrompt = null, ollamaModel = null) {
        return request('/ask/single', {
            method: 'POST',
            body: JSON.stringify({
                model,
                question,
                conversation_id: conversationId,
                system_prompt: systemPrompt,
                ollama_model: ollamaModel,
            }),
        });
    }

    // --- Ask (Streaming via SSE) ---
    function askStream(question, enabledModels, conversationId = null, systemPrompt = null, ollamaModel = null) {
        const params = new URLSearchParams({
            question,
            models: enabledModels.join(','),
        });
        if (conversationId) params.set('conversation_id', conversationId);
        if (systemPrompt) params.set('system_prompt', systemPrompt);
        if (ollamaModel) params.set('ollama_model', ollamaModel);

        return new EventSource(`${BASE_URL}/ask/stream?${params.toString()}`);
    }

    // --- Judge ---
    async function judge(question, gpt4Response, geminiResponse, ollamaResponse) {
        return request('/judge', {
            method: 'POST',
            body: JSON.stringify({
                question,
                gpt4_response: gpt4Response || '',
                gemini_response: geminiResponse || '',
                ollama_response: ollamaResponse || '',
            }),
        });
    }

    // --- Documents ---
    async function uploadDocument(file) {
        const formData = new FormData();
        formData.append('file', file);

        const url = `${BASE_URL}/documents/upload`;
        const response = await fetch(url, {
            method: 'POST',
            body: formData,
        });

        if (!response.ok) {
            const error = await response.json().catch(() => ({ detail: response.statusText }));
            throw new Error(error.detail || `Upload failed: HTTP ${response.status}`);
        }
        return response.json();
    }

    async function listDocuments() {
        return request('/documents/list');
    }

    async function deleteDocument(docId) {
        return request(`/documents/${docId}`, { method: 'DELETE' });
    }

    async function askRag(question, enabledModels, conversationId = null, ollamaModel = null) {
        return request('/ask/rag', {
            method: 'POST',
            body: JSON.stringify({
                question,
                enabled_models: enabledModels,
                conversation_id: conversationId,
                ollama_model: ollamaModel,
            }),
        });
    }

    // --- History ---
    async function getHistory() {
        return request('/history');
    }

    async function getConversation(convId) {
        return request(`/history/${convId}`);
    }

    async function deleteConversation(convId) {
        return request(`/history/${convId}`, { method: 'DELETE' });
    }

    async function exportConversation(convId, format = 'json') {
        return request(`/history/${convId}/export?format=${format}`);
    }

    async function voteResponse(conversationId, model, messageIndex = null) {
        return request('/history/vote', {
            method: 'POST',
            body: JSON.stringify({
                conversation_id: conversationId,
                model,
                message_index: messageIndex,
            }),
        });
    }

    // --- System Metrics ---
    async function getSystemMetrics() {
        return request('/metrics/system');
    }

    // --- Templates ---
    async function getTemplates() {
        return request('/templates');
    }

    return {
        setBaseUrl, getBaseUrl,
        healthCheck, getModels, getOllamaModels, getModelInfo,
        askBattle, askSingle, askStream,
        judge,
        uploadDocument, listDocuments, deleteDocument, askRag,
        getHistory, getConversation, deleteConversation, exportConversation, voteResponse,
        getSystemMetrics,
        getTemplates,
    };
})();
