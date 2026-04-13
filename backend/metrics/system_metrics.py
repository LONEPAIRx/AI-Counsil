"""
AI Council — System Metrics
Collects CPU, RAM, GPU, and disk metrics using psutil and GPUtil.
"""

import psutil


def get_system_metrics() -> dict:
    """Collect current system metrics.
    
    Returns:
        Dict with cpu, ram, gpu, and disk stats.
    """
    metrics = {
        "cpu": _get_cpu_metrics(),
        "ram": _get_ram_metrics(),
        "gpu": _get_gpu_metrics(),
        "disk": _get_disk_metrics(),
    }
    return metrics


def _get_cpu_metrics() -> dict:
    """Get CPU usage, per-core usage, temperature, and frequency."""
    try:
        cpu_percent = psutil.cpu_percent(interval=0.1)
        per_core = psutil.cpu_percent(interval=0.1, percpu=True)
        freq = psutil.cpu_freq()
        
        # Temperature — works on Linux, may not on Windows
        temp = None
        try:
            temps = psutil.sensors_temperatures()
            if temps:
                # Try common sensor names
                for name in ["coretemp", "cpu_thermal", "k10temp", "zenpower"]:
                    if name in temps:
                        temp = temps[name][0].current
                        break
                if temp is None:
                    # Take first available
                    first_sensor = list(temps.values())[0]
                    if first_sensor:
                        temp = first_sensor[0].current
        except (AttributeError, NotImplementedError):
            pass
        
        return {
            "usage_percent": cpu_percent,
            "per_core": per_core,
            "temperature_celsius": temp,
            "frequency_mhz": round(freq.current) if freq else None,
        }
    except Exception as e:
        return {"usage_percent": 0, "per_core": [], "temperature_celsius": None, "frequency_mhz": None, "error": str(e)}


def _get_ram_metrics() -> dict:
    """Get RAM usage stats."""
    try:
        mem = psutil.virtual_memory()
        return {
            "used_gb": round(mem.used / (1024 ** 3), 1),
            "total_gb": round(mem.total / (1024 ** 3), 1),
            "percent": mem.percent,
        }
    except Exception as e:
        return {"used_gb": 0, "total_gb": 0, "percent": 0, "error": str(e)}


def _get_gpu_metrics() -> dict:
    """Get GPU metrics using GPUtil (NVIDIA only).
    Wrapped in try/except — gracefully handles no-GPU machines.
    """
    try:
        import GPUtil
        gpus = GPUtil.getGPUs()
        if not gpus:
            return {"available": False, "message": "No GPU detected"}
        
        gpu = gpus[0]  # Primary GPU
        return {
            "available": True,
            "name": gpu.name,
            "vram_used_gb": round(gpu.memoryUsed / 1024, 1),
            "vram_total_gb": round(gpu.memoryTotal / 1024, 1),
            "vram_percent": round(gpu.memoryUtil * 100, 1) if gpu.memoryUtil else 0,
            "gpu_utilization_percent": round(gpu.load * 100, 1) if gpu.load else 0,
            "temperature_celsius": gpu.temperature,
        }
    except ImportError:
        return {"available": False, "message": "GPUtil not installed"}
    except Exception:
        return {"available": False, "message": "GPU metrics unavailable"}


def _get_disk_metrics() -> dict:
    """Get disk usage for the main drive."""
    try:
        disk = psutil.disk_usage("/")
        return {
            "used_gb": round(disk.used / (1024 ** 3), 1),
            "total_gb": round(disk.total / (1024 ** 3), 1),
            "percent": round(disk.percent, 1),
        }
    except Exception as e:
        return {"used_gb": 0, "total_gb": 0, "percent": 0, "error": str(e)}
