/**
 * AI Council — Utilities Module
 * Shared helper functions: copy, diff, format, toast, etc.
 */

const Utils = (() => {
    // --- Toast Notifications ---
    function showToast(message, type = 'info', duration = 3000) {
        const container = document.getElementById('toast-container');
        if (!container) return;

        const icons = {
            success: '✅',
            error: '❌',
            warning: '⚠️',
            info: 'ℹ️',
        };

        const toast = document.createElement('div');
        toast.className = `toast toast-${type}`;
        toast.innerHTML = `
            <span class="toast-icon">${icons[type] || 'ℹ️'}</span>
            <span class="toast-message">${message}</span>
        `;
        container.appendChild(toast);

        setTimeout(() => {
            toast.classList.add('removing');
            setTimeout(() => toast.remove(), 300);
        }, duration);
    }

    // --- Copy to Clipboard ---
    async function copyToClipboard(text) {
        try {
            await navigator.clipboard.writeText(text);
            showToast('Copied to clipboard', 'success', 2000);
        } catch (err) {
            // Fallback
            const textarea = document.createElement('textarea');
            textarea.value = text;
            document.body.appendChild(textarea);
            textarea.select();
            document.execCommand('copy');
            document.body.removeChild(textarea);
            showToast('Copied to clipboard', 'success', 2000);
        }
    }

    // --- Format Response Text ---
    function formatResponse(text) {
        if (!text) return '';

        // Escape HTML
        let formatted = escapeHtml(text);

        // Code blocks (```...```)
        formatted = formatted.replace(/```(\w*)\n([\s\S]*?)```/g, (match, lang, code) => {
            return `<pre><code class="language-${lang}">${code.trim()}</code></pre>`;
        });

        // Inline code (`...`)
        formatted = formatted.replace(/`([^`]+)`/g, '<code>$1</code>');

        // Bold (**...**)
        formatted = formatted.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');

        // Italic (*...*)
        formatted = formatted.replace(/\*(.+?)\*/g, '<em>$1</em>');

        // Line breaks
        formatted = formatted.replace(/\n/g, '<br>');

        return formatted;
    }

    function escapeHtml(text) {
        const map = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#039;' };
        return text.replace(/[&<>"']/g, c => map[c]);
    }

    // --- Diff View ---
    function generateDiff(textA, textB) {
        const wordsA = textA.split(/\s+/);
        const wordsB = textB.split(/\s+/);
        
        let result = '';
        const maxLen = Math.max(wordsA.length, wordsB.length);
        
        for (let i = 0; i < maxLen; i++) {
            const a = wordsA[i] || '';
            const b = wordsB[i] || '';
            
            if (a === b) {
                result += a + ' ';
            } else {
                if (a) result += `<span style="background: rgba(239, 68, 68, 0.2); text-decoration: line-through;">${a}</span> `;
                if (b) result += `<span style="background: rgba(16, 185, 129, 0.2);">${b}</span> `;
            }
        }
        
        return result;
    }

    // --- Update Model Metrics in UI ---
    function updateModelMetrics(model, metrics) {
        const timeEl = document.getElementById(`time-${model}`);
        const tokensEl = document.getElementById(`tokens-${model}`);
        const costEl = document.getElementById(`cost-${model}`);
        const tpsEl = document.getElementById(`tps-${model}`);

        if (timeEl) timeEl.textContent = metrics.total_response_time_seconds 
            ? `${metrics.total_response_time_seconds}s` : '--';
        if (tokensEl) tokensEl.textContent = metrics.total_tokens || '--';
        if (costEl) costEl.textContent = metrics.estimated_cost_usd !== undefined 
            ? (metrics.estimated_cost_usd === 0 ? 'Free' : `$${metrics.estimated_cost_usd.toFixed(4)}`) : '--';
        if (tpsEl) tpsEl.textContent = metrics.tokens_per_second 
            ? `${metrics.tokens_per_second} t/s` : '--';
    }

    // --- Update Judge Score ---
    function updateJudgeScore(model, score, reason) {
        const scoreEl = document.getElementById(`score-${model}`);
        if (scoreEl) {
            scoreEl.innerHTML = `⭐ ${score}/10`;
            scoreEl.title = reason || '';
            scoreEl.classList.remove('hidden');
        }
    }

    // --- Fullscreen View ---
    function openFullscreen(model, content) {
        const overlay = document.getElementById('fullscreen-overlay');
        const body = document.getElementById('fullscreen-body');
        const title = document.getElementById('fullscreen-title');

        if (!overlay || !body) return;

        const modelNames = { gpt4: 'GPT-4o', gemini: 'Gemini Pro', ollama: 'Ollama' };
        if (title) title.textContent = modelNames[model] || model;
        body.innerHTML = `<div class="response-text">${formatResponse(content)}</div>`;
        overlay.classList.add('open');
    }

    function closeFullscreen() {
        const overlay = document.getElementById('fullscreen-overlay');
        if (overlay) overlay.classList.remove('open');
    }

    // --- Format Timestamp ---
    function formatTime(isoString) {
        if (!isoString) return '';
        const date = new Date(isoString);
        return date.toLocaleString();
    }

    // --- Debounce ---
    function debounce(fn, delay) {
        let timer;
        return (...args) => {
            clearTimeout(timer);
            timer = setTimeout(() => fn(...args), delay);
        };
    }

    return {
        showToast, copyToClipboard, formatResponse, escapeHtml,
        generateDiff, updateModelMetrics, updateJudgeScore,
        openFullscreen, closeFullscreen, formatTime, debounce,
    };
})();
