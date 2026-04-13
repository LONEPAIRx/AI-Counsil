/**
 * AI Council — Streaming Module
 * Handles SSE event streams and updates the UI with token-by-token responses.
 */

const Streaming = (() => {
    let currentEventSource = null;

    /**
     * Start streaming responses from all enabled models.
     * @param {string} question - The user's question
     * @param {string[]} enabledModels - Array of model names
     * @param {string|null} conversationId - Existing conversation ID
     * @param {string|null} systemPrompt - System prompt
     * @param {string|null} ollamaModel - Specific Ollama model
     * @param {object} callbacks - Callback functions
     */
    function startStream(question, enabledModels, conversationId, systemPrompt, ollamaModel, callbacks) {
        // Close existing stream
        stopStream();

        const {
            onInit,           // (conversationId) => void
            onToken,          // (model, token) => void
            onModelDone,      // (model, fullResponse, metrics) => void
            onModelError,     // (model, error) => void
            onComplete,       // (conversationId) => void
            onConnectionError // (error) => void
        } = callbacks;

        // Track completed models and their responses
        const responses = {};
        const metrics = {};
        enabledModels.forEach(m => { responses[m] = ''; });

        try {
            const eventSource = API.askStream(
                question, enabledModels, conversationId, systemPrompt, ollamaModel
            );
            currentEventSource = eventSource;

            eventSource.addEventListener('init', (e) => {
                try {
                    const data = JSON.parse(e.data);
                    if (onInit) onInit(data.conversation_id);
                } catch (err) {
                    console.error('Error parsing init event:', err);
                }
            });

            eventSource.addEventListener('token', (e) => {
                try {
                    const data = JSON.parse(e.data);
                    const { model, token, done, full_response, metrics: tokenMetrics, error } = data;

                    if (error) {
                        if (onModelError) onModelError(model, error);
                        return;
                    }

                    if (!done && token) {
                        responses[model] = (responses[model] || '') + token;
                        if (onToken) onToken(model, token);
                    }

                    if (done) {
                        metrics[model] = tokenMetrics || {};
                        const finalResponse = full_response || responses[model] || '';
                        if (onModelDone) onModelDone(model, finalResponse, tokenMetrics || {});
                    }
                } catch (err) {
                    console.error('Error parsing token event:', err);
                }
            });

            eventSource.addEventListener('complete', (e) => {
                try {
                    const data = JSON.parse(e.data);
                    if (onComplete) onComplete(data.conversation_id);
                } catch (err) {
                    console.error('Error parsing complete event:', err);
                }
                eventSource.close();
                currentEventSource = null;
            });

            eventSource.onerror = (err) => {
                console.error('SSE connection error:', err);
                eventSource.close();
                currentEventSource = null;
                if (onConnectionError) onConnectionError('Stream connection lost');
            };
        } catch (err) {
            if (onConnectionError) onConnectionError(err.message);
        }
    }

    function stopStream() {
        if (currentEventSource) {
            currentEventSource.close();
            currentEventSource = null;
        }
    }

    function isStreaming() {
        return currentEventSource !== null;
    }

    return { startStream, stopStream, isStreaming };
})();
