import json, logging, time, random
from pathlib import Path
from functools import wraps
from adapters import MockAIServiceAdapter
from contracts import IAIServiceAdapter
logging.basicConfig(level=logging.INFO,format='{"timestamp": "%(asctime)s", "level": "%(levelname)s", "log": %(message)s}')
logger=logging.getLogger("BookingResilience")
_folder=Path(__file__).with_name("logs"); _folder.mkdir(exist_ok=True)
_berkas=logging.FileHandler(_folder/"resilience.jsonl",encoding="utf-8")
_berkas.setFormatter(logging.Formatter('{"timestamp": "%(asctime)s", "level": "%(levelname)s", "log": %(message)s}'))
logger.addHandler(_berkas); logger.setLevel(logging.INFO)
class RateLimitError(Exception): pass
def event(level,name,**data): logger.log(level,json.dumps({"event":name,"service":"ai_feedback",**data}))
def retry_with_backoff(max_retries=3,initial_delay=0.5,factor=2.0):
    def decorator(func):
        @wraps(func)
        def wrapper(*args,**kwargs):
            delay=initial_delay
            for attempt in range(1,max_retries+2):  # 1 percobaan awal + max_retries
                try:
                    hasil=func(*args,**kwargs)
                    event(logging.INFO,"attempt_success",attempt=attempt,status="berhasil")
                    return hasil
                except RateLimitError as exc:
                    event(logging.WARNING,"retry_attempt",attempt=attempt,status="gagal",delay_sec=delay,detail=str(exc))
                    if attempt==max_retries+1:
                        event(logging.ERROR,"max_retries_exceeded",action=func.__name__); raise
                    time.sleep(delay); delay*=factor
        return wrapper
    return decorator
class FlakyAICore:
    def __init__(self,failure_rate=0.0): self.failure_rate=failure_rate
    @retry_with_backoff(3,0.5,2.0)
    def call_remote_inference(self,prompt):
        if random.random()<self.failure_rate: raise RateLimitError("HTTP 429: layanan AI sibuk.")
        return MockAIServiceAdapter().analisa_feedback(prompt)
class ResilientFeedbackService:
    def __init__(self,ai_core): self.ai_core=ai_core
    def execute(self,prompt):
        started=time.time()
        try:
            result=self.ai_core.call_remote_inference(prompt)
            event(logging.INFO,"inference_success",latency_ms=round((time.time()-started)*1000,2))
            return result
        except Exception as exc:
            event(logging.ERROR,"inference_failed",error=str(exc))
            event(logging.INFO,"fallback_activated",reason="ai_down")
            return MockAIServiceAdapter().analisa_feedback(prompt).model_copy(update={"sumber":"cadangan"})
class ResilientAIAdapter(IAIServiceAdapter):
    # Menghubungkan retry + fallback ke BookingFeedbackService.
    def __init__(self,ai_core=None): self._service=ResilientFeedbackService(ai_core or FlakyAICore())
    def analisa_feedback(self,teks_feedback): return self._service.execute(teks_feedback)
