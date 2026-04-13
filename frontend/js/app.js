/**
 * AI Council — Main Application
 * Central state management, event listeners, and orchestration.
 */

const App = (() => {
    // --- Application State ---
    const state = {
        conversationId: null,
        currentMode: 'battle',  // 'battle' | 'document' | 'chat'
        enabledModels: ['ollama'], // Start with only Ollama (Aman's preference)
        ollamaModel: null,
        systemPrompt: '',
        ragMode: false,
        isLoading: false,
        responses: { gpt4: '', gemini: '', ollama: '' },
        theme: localStorage.getItem('ai_council_theme') || 'dark',
        promptHistory: JSON.parse(localStorage.getItem('ai_council_prompts') || '[]'),
    };

    // --- Init ---
    function init() {
        console.log('🧠 AI Council initializing...');

        // Apply theme
        applyTheme(state.theme);

        // Setup event listeners
        setupEventListeners();

        // Load data
        History.load();
        MetricsPanel.start();
        DocumentMode.initUpload();
        loadOllamaModels();
        loadTemplates();
        renderPromptChips();
        checkBackendHealth();
        
        // Dynamic layout init
        updateGridColumns();
        updateModelToggleUI();

        console.log('✅ AI Council ready');
    }

    function setupEventListeners() {
        // Ask button
        const askBtn = document.getElementById('ask-btn');
        if (askBtn) askBtn.addEventListener('click', handleAsk);

        // Stop button
        const stopBtn = document.getElementById('stop-btn');
        if (stopBtn) stopBtn.addEventListener('click', handleStop);

        // Input field — Enter to send (Shift+Enter for newline)
        const input = document.getElementById('prompt-input');
        if (input) {
            input.addEventListener('keydown', (e) => {
                if (e.key === 'Enter' && !e.shiftKey) {
                    e.preventDefault();
                    handleAsk();
                }
            });
            // Auto-resize
            input.addEventListener('input', () => {
                input.style.height = 'auto';
                input.style.height = Math.min(input.scrollHeight, 200) + 'px';
            });
        }

        // Mode buttons
        document.querySelectorAll('.mode-btn').forEach(btn => {
            btn.addEventListener('click', () => setMode(btn.dataset.mode));
        });

        // Theme toggle
        const themeBtn = document.getElementById('theme-toggle');
        if (themeBtn) themeBtn.addEventListener('click', toggleTheme);

        // Settings button
        const settingsBtn = document.getElementById('settings-btn');
        if (settingsBtn) settingsBtn.addEventListener('click', openSettings);

        // Sidebar toggle
        const sidebarBtn = document.getElementById('sidebar-toggle');
        if (sidebarBtn) sidebarBtn.addEventListener('click', toggleSidebar);

        // New chat button
        const newChatBtn = document.getElementById('new-chat-btn');
        if (newChatBtn) newChatBtn.addEventListener('click', newChat);

        // Model toggles
        document.querySelectorAll('.model-toggle').forEach(toggle => {
            toggle.addEventListener('click', () => toggleModel(toggle.dataset.model));
        });

        // RAG toggle
        const ragToggle = document.getElementById('rag-toggle');
        if (ragToggle) ragToggle.addEventListener('click', () => DocumentMode.toggle());

        // Templates dropdown
        const templatesBtn = document.getElementById('templates-btn');
        if (templatesBtn) templatesBtn.addEventListener('click', toggleTemplatesDropdown);

        // Upload button
        const uploadBtn = document.getElementById('upload-btn');
        if (uploadBtn) uploadBtn.addEventListener('click', openUploadModal);

        // Begin button (Intro Overlay)
        const beginBtn = document.getElementById('begin-btn');
        if (beginBtn) {
            beginBtn.addEventListener('click', () => {
                const overlay = document.getElementById('intro-overlay');
                if (overlay) overlay.classList.add('hidden');
                // Optional: focus input after transition
                setTimeout(() => {
                    const input = document.getElementById('prompt-input');
                    if (input) input.focus();
                }, 1000);
            });
        }

        // Fullscreen close
        const fsClose = document.getElementById('fullscreen-close');
        if (fsClose) fsClose.addEventListener('click', Utils.closeFullscreen);

        // Modal close (settings)
        const modalClose = document.getElementById('modal-close');
        if (modalClose) modalClose.addEventListener('click', closeSettings);

        // Save system prompt
        const savePromptBtn = document.getElementById('save-system-prompt');
        if (savePromptBtn) savePromptBtn.addEventListener('click', saveSystemPrompt);

        // Close dropdowns on outside click
        document.addEventListener('click', (e) => {
            if (!e.target.closest('.dropdown')) {
                document.querySelectorAll('.dropdown-menu').forEach(m => m.classList.remove('open'));
            }
        });

        // Ollama model selector
        const ollamaSelect = document.getElementById('ollama-model-select');
        if (ollamaSelect) {
            ollamaSelect.addEventListener('change', (e) => {
                state.ollamaModel = e.target.value;
            });
        }
    }

    // --- Ask Handler ---
    async function handleAsk() {
        const input = document.getElementById('prompt-input');
        const question = input?.value?.trim();

        if (!question || state.isLoading) return;

        // Save to prompt history
        addToPromptHistory(question);

        // Clear input
        input.value = '';
        input.style.height = 'auto';

        // Set loading state
        setLoading(true);
        clearResponses();
        showSkeletons();

        const enabledModels = state.enabledModels.filter(m => m);

        if (enabledModels.length === 0) {
            Utils.showToast('Enable at least one model', 'warning');
            setLoading(false);
            return;
        }

        // Check if RAG mode
        if (DocumentMode.isEnabled()) {
            await handleRagAsk(question, enabledModels);
            return;
        }

        // Streaming battle mode
        Streaming.startStream(
            question,
            enabledModels,
            state.conversationId,
            state.systemPrompt || null,
            state.ollamaModel,
            {
                onInit: (convId) => {
                    state.conversationId = convId;
                },
                onToken: (model, token) => {
                    hideSkeletons(model);
                    appendToken(model, token);
                },
                onModelDone: (model, fullResponse, metrics) => {
                    state.responses[model] = fullResponse;
                    hideSkeletons(model);
                    removeCursor(model);
                    Utils.updateModelMetrics(model, metrics);
                    updateColumnStatus(model, 'Done');
                },
                onModelError: (model, error) => {
                    hideSkeletons(model);
                    showModelError(model, error);
                    updateColumnStatus(model, 'Error');
                },
                onComplete: async (convId) => {
                    setLoading(false);
                    state.conversationId = convId;
                    History.load();

                    // Auto-trigger judge if all models responded
                    const respondedModels = enabledModels.filter(m => state.responses[m]);
                    if (respondedModels.length >= 2) {
                        triggerJudge(question);
                    }
                },
                onConnectionError: (error) => {
                    setLoading(false);
                    Utils.showToast(`Connection error: ${error}`, 'error');
                    clearSkeletons();
                },
            }
        );
    }

    async function handleRagAsk(question, enabledModels) {
        try {
            const result = await API.askRag(question, enabledModels, state.conversationId, state.ollamaModel);

            (result.results || []).forEach(r => {
                const body = document.getElementById(`response-${r.model}`);
                if (body) {
                    hideSkeletons(r.model);
                    if (r.error) {
                        showModelError(r.model, r.error);
                    } else {
                        body.innerHTML = `<div class="response-text">${Utils.formatResponse(r.response)}</div>`;
                        state.responses[r.model] = r.response;
                    }
                    if (r.metrics) Utils.updateModelMetrics(r.model, r.metrics);
                }
            });

            // Show sources
            if (result.sources && result.sources.length > 0) {
                showSources(result.sources);
            }

            setLoading(false);
            History.load();
        } catch (err) {
            setLoading(false);
            Utils.showToast(`RAG error: ${err.message}`, 'error');
            clearSkeletons();
        }
    }

    // --- Judge ---
    async function triggerJudge(question) {
        const banner = document.getElementById('judge-banner');
        if (banner) {
            banner.classList.remove('hidden');
            banner.querySelector('.judge-banner-text').textContent = 'Judging responses...';
        }

        try {
            const result = await API.judge(
                question,
                state.responses.gpt4 || '',
                state.responses.gemini || '',
                state.responses.ollama || ''
            );

            if (result.scores) {
                Object.entries(result.scores).forEach(([model, data]) => {
                    Utils.updateJudgeScore(model, data.score, data.reason);
                });
            }

            if (banner && result.winner) {
                const modelNames = { gpt4: 'GPT-4o', gemini: 'Gemini Pro', ollama: 'Ollama' };
                banner.querySelector('.judge-banner-text').innerHTML = `
                    🏆 <span class="judge-banner-winner">${modelNames[result.winner] || result.winner}</span> wins — ${result.summary || ''}
                `;
            }
        } catch (err) {
            console.error('Judge failed:', err);
            if (banner) banner.querySelector('.judge-banner-text').textContent = 'Judge unavailable';
        }
    }

    // --- UI Helpers ---
    function appendToken(model, token) {
        const body = document.getElementById(`response-${model}`);
        if (!body) return;

        let textEl = body.querySelector('.response-text');
        if (!textEl) {
            body.innerHTML = '';
            textEl = document.createElement('div');
            textEl.className = 'response-text';
            body.appendChild(textEl);
        }

        // Remove existing cursor
        const cursor = textEl.querySelector('.typing-cursor');
        if (cursor) cursor.remove();

        // Append token
        textEl.innerHTML += Utils.escapeHtml(token);

        // Add cursor
        const newCursor = document.createElement('span');
        newCursor.className = 'typing-cursor';
        textEl.appendChild(newCursor);

        // Auto-scroll
        body.scrollTop = body.scrollHeight;
    }

    function removeCursor(model) {
        const body = document.getElementById(`response-${model}`);
        if (!body) return;
        const cursor = body.querySelector('.typing-cursor');
        if (cursor) cursor.remove();

        // Re-format the complete response
        const textEl = body.querySelector('.response-text');
        if (textEl && state.responses[model]) {
            textEl.innerHTML = Utils.formatResponse(state.responses[model]);
        }
    }

    function showSkeletons() {
        state.enabledModels.forEach(model => {
            const body = document.getElementById(`response-${model}`);
            if (body) {
                body.innerHTML = `
                    <div class="skeleton-loader" id="skeleton-${model}">
                        <div class="skeleton-line"></div>
                        <div class="skeleton-line"></div>
                        <div class="skeleton-line"></div>
                        <div class="skeleton-line"></div>
                    </div>
                `;
            }
            updateColumnStatus(model, 'Thinking...');
        });
    }

    function hideSkeletons(model) {
        const skeleton = document.getElementById(`skeleton-${model}`);
        if (skeleton) skeleton.remove();
    }

    function clearSkeletons() {
        state.enabledModels.forEach(model => hideSkeletons(model));
    }

    function clearResponses() {
        ['gpt4', 'gemini', 'ollama'].forEach(model => {
            const body = document.getElementById(`response-${model}`);
            if (body) body.innerHTML = `
                <div class="empty-state">
                    <div class="empty-state-icon">💭</div>
                    <div class="empty-state-text">Waiting for a question...</div>
                </div>
            `;
            state.responses[model] = '';
            Utils.updateModelMetrics(model, {});
            updateColumnStatus(model, 'Ready');
            const score = document.getElementById(`score-${model}`);
            if (score) score.classList.add('hidden');
        });
        const banner = document.getElementById('judge-banner');
        if (banner) banner.classList.add('hidden');
    }

    function showModelError(model, error) {
        const body = document.getElementById(`response-${model}`);
        if (body) {
            body.innerHTML = `
                <div class="error-banner">
                    <span class="error-banner-icon">⚠️</span>
                    <span class="error-banner-text">${Utils.escapeHtml(error)}</span>
                </div>
            `;
        }
    }

    function showSources(sources) {
        // Could display sources below responses
        console.log('RAG Sources:', sources);
    }

    function updateColumnStatus(model, status) {
        const el = document.getElementById(`status-${model}`);
        if (el) el.textContent = status;
    }

    function setLoading(loading) {
        state.isLoading = loading;
        const askBtn = document.getElementById('ask-btn');
        const stopBtn = document.getElementById('stop-btn');

        if (askBtn) {
            askBtn.disabled = loading;
            askBtn.innerHTML = loading
                ? '<span class="btn-spinner">⏳</span> Running...'
                : '▶ Ask';
            
            // Hide Ask button when loading, show Stop button instead (optional design choice)
            // But Aman said "stop llm working mid if we gave wrong prompt", 
            // so we keep both or swap. Swapping is cleaner.
            askBtn.classList.toggle('hidden', loading);
        }

        if (stopBtn) {
            stopBtn.classList.toggle('hidden', !loading);
        }
    }

    function handleStop() {
        console.log('🛑 Stopping generation...');
        Streaming.stopStream();
        setLoading(false);
        
        // Finalize UI for all columns
        state.enabledModels.forEach(model => {
            hideSkeletons(model);
            removeCursor(model);
            updateColumnStatus(model, 'Cancelled');
        });

        Utils.showToast('Generation stopped', 'info');
    }

    // --- Model Toggles ---
    function toggleModel(model) {
        const idx = state.enabledModels.indexOf(model);
        if (idx >= 0) {
            state.enabledModels.splice(idx, 1);
        } else {
            state.enabledModels.push(model);
        }

        const toggle = document.querySelector(`.model-toggle[data-model="${model}"]`);
        if (toggle) toggle.classList.toggle('enabled', state.enabledModels.includes(model));

        // Show/hide column
        const column = document.getElementById(`col-${model}`);
        if (column) column.classList.toggle('hidden', !state.enabledModels.includes(model));

        // Update grid
        updateGridColumns();
    }

    function updateGridColumns() {
        const grid = document.querySelector('.response-columns');
        if (!grid) return;
        
        // Hide/Show columns based on state
        ['gpt4', 'gemini', 'ollama'].forEach(model => {
            const col = document.getElementById(`col-${model}`);
            if (col) {
                const isEnabled = state.enabledModels.includes(model);
                col.classList.toggle('hidden', !isEnabled);
            }
        });

        const activeModels = state.enabledModels.length || 1;
        grid.style.gridTemplateColumns = `repeat(${activeModels}, 1fr)`;
    }

    function updateModelToggleUI() {
        document.querySelectorAll('.model-toggle').forEach(toggle => {
            const model = toggle.dataset.model;
            const isEnabled = state.enabledModels.includes(model);
            toggle.classList.toggle('enabled', isEnabled);
        });
    }

    // --- Mode Switching ---
    function setMode(mode) {
        state.currentMode = mode;
        document.querySelectorAll('.mode-btn').forEach(btn => {
            btn.classList.toggle('active', btn.dataset.mode === mode);
        });

        // Show/hide document-specific UI
        const docUI = document.getElementById('document-mode-ui');
        if (docUI) docUI.classList.toggle('hidden', mode !== 'document');
    }

    // --- Theme ---
    function toggleTheme() {
        state.theme = state.theme === 'dark' ? 'light' : 'dark';
        applyTheme(state.theme);
        localStorage.setItem('ai_council_theme', state.theme);
    }

    function applyTheme(theme) {
        document.documentElement.setAttribute('data-theme', theme);
        const btn = document.getElementById('theme-toggle');
        if (btn) btn.textContent = theme === 'dark' ? '☀️' : '🌙';
    }

    // --- Sidebar ---
    function toggleSidebar() {
        const sidebar = document.querySelector('.sidebar');
        if (sidebar) sidebar.classList.toggle('collapsed');
    }

    // --- New Chat ---
    function newChat() {
        state.conversationId = null;
        state.responses = { gpt4: '', gemini: '', ollama: '' };
        clearResponses();
        History.load();
        const input = document.getElementById('prompt-input');
        if (input) input.focus();
    }

    // --- Ollama Models ---
    async function loadOllamaModels() {
        try {
            const data = await API.getOllamaModels();
            const select = document.getElementById('ollama-model-select');
            if (select && data.models) {
                select.innerHTML = data.models.map(m =>
                    `<option value="${m.name}">${m.name}</option>`
                ).join('');
                if (data.models.length > 0) {
                    state.ollamaModel = data.models[0].name;
                }
            }
        } catch (err) {
            console.log('Ollama not available — local models disabled');
        }
    }

    // --- Templates ---
    async function loadTemplates() {
        try {
            const data = await API.getTemplates();
            const menu = document.getElementById('templates-menu');
            if (menu && data.templates) {
                menu.innerHTML = Object.entries(data.templates).map(([key, tpl]) => `
                    <button class="dropdown-item" onclick="App.applyTemplate('${key}')">
                        <span class="dropdown-item-icon">${tpl.icon}</span>
                        <span>${tpl.name}</span>
                    </button>
                `).join('');
            }
        } catch (err) {
            console.log('Failed to load templates');
        }
    }

    function applyTemplate(key) {
        // Close dropdown
        document.querySelectorAll('.dropdown-menu').forEach(m => m.classList.remove('open'));

        // We need to get the template from cache or API
        const input = document.getElementById('prompt-input');
        const templates = {
            code_review: "Review the following code for bugs, performance issues, and best practices. Suggest improvements:\n\n",
            eli5: "Explain the following concept in very simple terms, as if explaining to a 5-year-old:\n\n",
            debug: "Find the bugs in this code, explain what's wrong, and provide the corrected version:\n\n",
            summarize: "Provide a concise, well-structured summary of the following text. Include key points and takeaways:\n\n",
            translate: "Translate the following text to English (or if already in English, translate to Spanish). Preserve tone and meaning:\n\n",
            essay_writing: "Write a well-structured essay or article on the following topic:\n\n",
        };

        if (input && templates[key]) {
            input.value = templates[key];
            input.focus();
            input.style.height = Math.min(input.scrollHeight, 200) + 'px';
        }
    }

    function toggleTemplatesDropdown() {
        const menu = document.getElementById('templates-menu');
        if (menu) menu.classList.toggle('open');
    }

    // --- Prompt History ---
    function addToPromptHistory(prompt) {
        state.promptHistory = [prompt, ...state.promptHistory.filter(p => p !== prompt)].slice(0, 20);
        localStorage.setItem('ai_council_prompts', JSON.stringify(state.promptHistory));
        renderPromptChips();
    }

    function renderPromptChips() {
        const container = document.getElementById('prompt-chips');
        if (!container) return;

        container.innerHTML = state.promptHistory.slice(0, 8).map(p => `
            <button class="prompt-chip" onclick="App.usePrompt(this)" title="${Utils.escapeHtml(p)}">${Utils.escapeHtml(p.slice(0, 40))}${p.length > 40 ? '...' : ''}</button>
        `).join('');
    }

    function usePrompt(chipEl) {
        const input = document.getElementById('prompt-input');
        if (input) {
            input.value = chipEl.title;
            input.focus();
        }
    }

    // --- Settings Modal ---
    function openSettings() {
        const overlay = document.getElementById('settings-overlay');
        if (overlay) overlay.classList.add('open');

        const textarea = document.getElementById('system-prompt-input');
        if (textarea) textarea.value = state.systemPrompt;

        const backendUrl = document.getElementById('backend-url-input');
        if (backendUrl) backendUrl.value = API.getBaseUrl();
    }

    function closeSettings() {
        const overlay = document.getElementById('settings-overlay');
        if (overlay) overlay.classList.remove('open');
    }

    function saveSystemPrompt() {
        const textarea = document.getElementById('system-prompt-input');
        if (textarea) {
            state.systemPrompt = textarea.value;
        }

        const backendUrl = document.getElementById('backend-url-input');
        if (backendUrl && backendUrl.value) {
            API.setBaseUrl(backendUrl.value.trim());
        }

        closeSettings();
        Utils.showToast('Settings saved', 'success');
    }

    async function switchToConversation(convId) {
        if (!convId) return;

        try {
            // 1. Fetch full conversation from backend
            const conv = await API.getConversation(convId);
            if (!conv) throw new Error('Conversation not found');

            // 2. Clear current UI and state response tracking
            clearResponses();
            state.conversationId = convId;

            // 3. Scan messages to see which models participated
            const usedModels = new Set(['ollama']); // Ollama is always our base
            const assistantMessages = (conv.messages || []).filter(m => m.role === 'assistant');

            // 4. Populate model columns with the LATEST response for each model
            assistantMessages.forEach(msg => {
                const model = msg.model;
                if (!model) return;
                
                usedModels.add(model);
                state.responses[model] = msg.content;

                const body = document.getElementById(`response-${model}`);
                if (body) {
                    body.innerHTML = `<div class="response-text">${Utils.formatResponse(msg.content)}</div>`;
                    if (msg.metrics) {
                        Utils.updateModelMetrics(model, msg.metrics);
                    }
                }
            });

            // 5. Update UI Layout to show/hide correct columns
            state.enabledModels = Array.from(usedModels);
            updateModelToggleUI();
            updateGridColumns();

            // 6. Refresh sidebar active state
            History.render();
            
        } catch (err) {
            console.error('Failed to switch conversation:', err);
            Utils.showToast('Failed to load conversation history', 'error');
        }
    }

    // --- Upload Modal ---
    function openUploadModal() {
        const overlay = document.getElementById('upload-overlay');
        if (overlay) overlay.classList.add('open');
        DocumentMode.loadDocuments();
    }

    function closeUploadModal() {
        const overlay = document.getElementById('upload-overlay');
        if (overlay) overlay.classList.remove('open');
    }

    // --- Column Action Handlers ---
    function copyResponse(model) {
        const text = state.responses[model];
        if (text) {
            Utils.copyToClipboard(text);
        } else {
            Utils.showToast('No response to copy', 'warning');
        }
    }

    function expandResponse(model) {
        Utils.openFullscreen(model, state.responses[model] || 'No response');
    }

    async function voteResponse(model) {
        if (!state.conversationId) {
            Utils.showToast('No conversation to vote on', 'warning');
            return;
        }

        try {
            await API.voteResponse(state.conversationId, model);
            // Update UI
            document.querySelectorAll('.column-action-btn.vote-btn').forEach(btn => btn.classList.remove('voted'));
            const btn = document.querySelector(`.vote-btn[data-model="${model}"]`);
            if (btn) btn.classList.add('voted');
            Utils.showToast(`Voted for ${model}`, 'success');
        } catch (err) {
            Utils.showToast('Vote failed', 'error');
        }
    }

    // --- Health Check ---
    async function checkBackendHealth() {
        try {
            await API.healthCheck();
            Utils.showToast('Connected to backend', 'success', 2000);
        } catch (err) {
            Utils.showToast('Backend not reachable — start the server first', 'error', 5000);
        }
    }

    return {
        state, init, clearResponses,
        handleAsk, toggleModel, setMode, toggleTheme, newChat,
        applyTemplate, usePrompt,
        openSettings, closeSettings, saveSystemPrompt,
        openUploadModal, closeUploadModal,
        copyResponse, expandResponse, voteResponse,
        updateGridColumns, updateModelToggleUI,
        switchToConversation // Exported for History module
    };
})();

// --- Boot ---
document.addEventListener('DOMContentLoaded', App.init);
