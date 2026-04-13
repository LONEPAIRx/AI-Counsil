/**
 * AI Council — Document Mode Module
 * File upload, RAG toggle, and document manager for Document Mode.
 */

const DocumentMode = (() => {
    let isActive = false;
    let documents = [];

    function toggle() {
        isActive = !isActive;
        const btn = document.getElementById('rag-toggle');
        if (btn) {
            btn.classList.toggle('active', isActive);
            btn.querySelector('.rag-status').textContent = isActive ? 'ON' : 'OFF';
        }
        App.state.ragMode = isActive;
    }

    function isEnabled() {
        return isActive;
    }

    // --- File Upload ---
    function initUpload() {
        const uploadArea = document.getElementById('upload-area');
        const fileInput = document.getElementById('file-input');

        if (!uploadArea || !fileInput) return;

        // Click to upload
        uploadArea.addEventListener('click', () => fileInput.click());

        // Drag and drop
        uploadArea.addEventListener('dragover', (e) => {
            e.preventDefault();
            uploadArea.classList.add('dragover');
        });

        uploadArea.addEventListener('dragleave', () => {
            uploadArea.classList.remove('dragover');
        });

        uploadArea.addEventListener('drop', (e) => {
            e.preventDefault();
            uploadArea.classList.remove('dragover');
            const files = e.dataTransfer.files;
            if (files.length > 0) handleUpload(files[0]);
        });

        // File input change
        fileInput.addEventListener('change', (e) => {
            if (e.target.files.length > 0) {
                handleUpload(e.target.files[0]);
                e.target.value = ''; // Reset
            }
        });
    }

    async function handleUpload(file) {
        const maxSize = 50 * 1024 * 1024; // 50MB
        if (file.size > maxSize) {
            Utils.showToast('File too large. Maximum 50MB.', 'error');
            return;
        }

        const uploadArea = document.getElementById('upload-area');
        if (uploadArea) {
            uploadArea.innerHTML = `
                <div class="upload-area-icon">⏳</div>
                <div class="upload-area-text">Uploading and processing...</div>
                <div class="upload-area-hint">${file.name}</div>
            `;
        }

        try {
            const result = await API.uploadDocument(file);
            
            if (result.error) {
                Utils.showToast(`Upload error: ${result.error}`, 'error');
            } else {
                Utils.showToast(`Uploaded "${file.name}" — ${result.chunks} chunks created`, 'success');
                // Auto-enable RAG mode
                if (!isActive) toggle();
            }
            
            await loadDocuments();
        } catch (err) {
            Utils.showToast(`Upload failed: ${err.message}`, 'error');
        }

        resetUploadUI();
    }

    function resetUploadUI() {
        const uploadArea = document.getElementById('upload-area');
        if (uploadArea) {
            uploadArea.innerHTML = `
                <div class="upload-area-icon">📎</div>
                <div class="upload-area-text">Drop files here or click to upload</div>
                <div class="upload-area-hint">PDF, TXT, MD, CSV — Max 50MB</div>
            `;
        }
    }

    // --- Document List ---
    async function loadDocuments() {
        try {
            const data = await API.listDocuments();
            documents = data.documents || [];
            renderDocuments();
        } catch (err) {
            console.error('Failed to load documents:', err);
        }
    }

    function renderDocuments() {
        const list = document.getElementById('doc-list');
        if (!list) return;

        if (documents.length === 0) {
            list.innerHTML = '<div style="color: var(--text-muted); font-size: 0.8rem; padding: 8px;">No documents uploaded</div>';
            return;
        }

        list.innerHTML = documents.map(doc => `
            <div class="doc-item">
                <span class="doc-item-icon">📄</span>
                <div class="doc-item-info">
                    <div class="doc-item-name">${escapeHtml(doc.filename)}</div>
                    <div class="doc-item-meta">${doc.total_chunks} chunks</div>
                </div>
                <button class="doc-item-delete" onclick="DocumentMode.removeDoc('${doc.doc_id}')" title="Delete">🗑️</button>
            </div>
        `).join('');
    }

    async function removeDoc(docId) {
        try {
            await API.deleteDocument(docId);
            documents = documents.filter(d => d.doc_id !== docId);
            renderDocuments();
            Utils.showToast('Document removed', 'success');
        } catch (err) {
            Utils.showToast('Failed to remove document', 'error');
        }
    }

    function escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    return { toggle, isEnabled, initUpload, loadDocuments, renderDocuments, removeDoc };
})();
