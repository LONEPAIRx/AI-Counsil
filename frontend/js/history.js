/**
 * AI Council — History Module
 * Manages chat history sidebar: load, display, delete, reload conversations.
 */

const History = (() => {
    let conversations = [];

    async function load() {
        try {
            const data = await API.getHistory();
            conversations = data.conversations || [];
            render();
        } catch (err) {
            console.error('Failed to load history:', err);
        }
    }

    function render() {
        const list = document.getElementById('history-list');
        if (!list) return;

        if (conversations.length === 0) {
            list.innerHTML = `
                <div class="empty-state" style="padding: 24px 16px;">
                    <div class="empty-state-icon">💬</div>
                    <div class="empty-state-text">No conversations yet</div>
                </div>
            `;
            return;
        }

        list.innerHTML = conversations.map(conv => `
            <div class="history-item ${conv.id === App.state.conversationId ? 'active' : ''}"
                 data-id="${conv.id}" onclick="History.select('${conv.id}')">
                <span class="history-item-icon">💬</span>
                <span class="history-item-title">${escapeHtml(conv.title)}</span>
                <button class="history-item-delete" onclick="event.stopPropagation(); History.remove('${conv.id}')" title="Delete">🗑️</button>
            </div>
        `).join('');
    }

    async function select(convId) {
        // Delegate to App for atomic switching
        await App.switchToConversation(convId);
    }

    async function remove(convId) {
        try {
            await API.deleteConversation(convId);
            conversations = conversations.filter(c => c.id !== convId);
            
            if (App.state.conversationId === convId) {
                App.state.conversationId = null;
                App.clearResponses();
            }
            
            render();
            Utils.showToast('Conversation deleted', 'success');
        } catch (err) {
            Utils.showToast('Failed to delete conversation', 'error');
        }
    }

    async function exportConv(convId, format = 'json') {
        try {
            const data = await API.exportConversation(convId, format);
            const blob = new Blob([data.content], { type: 'text/plain' });
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `conversation_${convId}.${format === 'json' ? 'json' : 'txt'}`;
            a.click();
            URL.revokeObjectURL(url);
            Utils.showToast('Conversation exported', 'success');
        } catch (err) {
            Utils.showToast('Export failed', 'error');
        }
    }

    function escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    return { load, render, select, remove, exportConv };
})();
