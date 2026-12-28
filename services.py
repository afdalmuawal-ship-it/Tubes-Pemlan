from adapters import MockAIServiceAdapter
class BookingFeedbackService:
    def __init__(self, ai_adapter): self._ai_adapter = ai_adapter
    def proses_feedback(self, booking_id, catatan):
        hasil = self._ai_adapter.analisa_feedback(catatan)
        return {"booking_id":booking_id,"hasil_ai":hasil.model_dump(),"status":"SELESAI_DIANALISIS"}
