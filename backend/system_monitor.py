import psutil
import platform
from datetime import datetime

class SystemMonitor:
    def __init__(self):
        self.boot_time = psutil.boot_time()
    
    def get_system_stats(self):
        cpu_percent = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        
        uptime_seconds = datetime.now().timestamp() - self.boot_time
        uptime_hours = int(uptime_seconds // 3600)
        
        return {
            'cpu_usage': cpu_percent,
            'memory_usage': memory.percent,
            'memory_total': self._bytes_to_gb(memory.total),
            'memory_used': self._bytes_to_gb(memory.used),
            'disk_usage': disk.percent,
            'disk_total': self._bytes_to_gb(disk.total),
            'disk_used': self._bytes_to_gb(disk.used),
            'uptime_hours': uptime_hours,
            'platform': platform.system()
        }
    
    def get_cpu_usage(self):
        return psutil.cpu_percent(interval=1)
    
    def get_memory_usage(self):
        return psutil.virtual_memory().percent
    
    def get_disk_usage(self):
        return psutil.disk_usage('/').percent
    
    def get_uptime(self):
        uptime_seconds = datetime.now().timestamp() - self.boot_time
        return int(uptime_seconds // 3600)
    
    def get_network_stats(self):
        net_io = psutil.net_io_counters()
        
        return {
            'bytes_sent': self._bytes_to_mb(net_io.bytes_sent),
            'bytes_recv': self._bytes_to_mb(net_io.bytes_recv),
            'packets_sent': net_io.packets_sent,
            'packets_recv': net_io.packets_recv
        }
    
    def _bytes_to_gb(self, bytes_value):
        return round(bytes_value / (1024 ** 3), 2)
    
    def _bytes_to_mb(self, bytes_value):
        return round(bytes_value / (1024 ** 2), 2)
