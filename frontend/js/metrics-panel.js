/**
 * AI Council — Metrics Panel Module
 * Polls system metrics every 2 seconds and updates progress bars.
 */

const MetricsPanel = (() => {
    let pollInterval = null;
    const POLL_MS = 2000;

    function start() {
        update(); // Initial fetch
        pollInterval = setInterval(update, POLL_MS);
    }

    function stop() {
        if (pollInterval) {
            clearInterval(pollInterval);
            pollInterval = null;
        }
    }

    async function update() {
        try {
            const data = await API.getSystemMetrics();
            renderCPU(data.cpu);
            renderRAM(data.ram);
            renderGPU(data.gpu);
            renderDisk(data.disk);
        } catch (err) {
            // Silently fail — metrics are non-critical
        }
    }

    function renderCPU(cpu) {
        const bar = document.getElementById('cpu-bar');
        const value = document.getElementById('cpu-value');
        const temp = document.getElementById('cpu-temp');

        if (bar) bar.style.width = `${cpu.usage_percent || 0}%`;
        if (value) value.textContent = `${Math.round(cpu.usage_percent || 0)}%`;
        if (temp && cpu.temperature_celsius) {
            temp.textContent = `${Math.round(cpu.temperature_celsius)}°C`;
            temp.classList.remove('hidden');
        }
    }

    function renderRAM(ram) {
        const bar = document.getElementById('ram-bar');
        const value = document.getElementById('ram-value');

        if (bar) bar.style.width = `${ram.percent || 0}%`;
        if (value) value.textContent = `${ram.used_gb}/${ram.total_gb}GB`;
    }

    function renderGPU(gpu) {
        const container = document.getElementById('gpu-metric');
        if (!container) return;

        if (!gpu || !gpu.available) {
            container.classList.add('hidden');
            return;
        }

        container.classList.remove('hidden');
        const bar = document.getElementById('gpu-bar');
        const value = document.getElementById('gpu-value');
        const temp = document.getElementById('gpu-temp');
        const name = document.getElementById('gpu-name');

        if (bar) bar.style.width = `${gpu.gpu_utilization_percent || 0}%`;
        if (value) value.textContent = `${Math.round(gpu.gpu_utilization_percent || 0)}%`;
        if (temp && gpu.temperature_celsius) temp.textContent = `${gpu.temperature_celsius}°C`;
        if (name) name.textContent = gpu.name || 'GPU';
    }

    function renderDisk(disk) {
        const bar = document.getElementById('disk-bar');
        const value = document.getElementById('disk-value');

        if (bar) bar.style.width = `${disk.percent || 0}%`;
        if (value) value.textContent = `${disk.used_gb}/${disk.total_gb}GB`;
    }

    return { start, stop, update };
})();
