from abc import ABC, abstractmethod
from collections import namedtuple, Counter, defaultdict

LogEntry = namedtuple("LogEntry", ["ip_address", "endpoint", "status_code"])

class ILogTracker(ABC):
    @abstractmethod
    def record_log(self, entry: LogEntry): pass
    @abstractmethod
    def get_frequency_by_status(self): pass

class MemoryLogTracker(ILogTracker):
    def __init__(self):
        self._riwayat = []
        self._status = Counter()
        self._endpoint = defaultdict(list)
        self._ip = set()
    def record_log(self, entry):
        self._riwayat.append(entry)
        self._status[entry.status_code] += 1
        self._endpoint[entry.status_code].append(entry.endpoint)
        self._ip.add(entry.ip_address)
    def get_frequency_by_status(self): return dict(self._status)
    def ringkasan(self):
        return {"total_request": len(self._riwayat), "per_status": self.get_frequency_by_status(),
                "endpoint_per_status": dict(self._endpoint), "jumlah_ip_unik": len(self._ip)}
