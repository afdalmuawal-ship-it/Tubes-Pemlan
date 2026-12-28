from pydantic import BaseModel, Field
from datetime import date, time
class BookingCreate(BaseModel):
    nama_pemesan: str = Field(..., min_length=3, max_length=100)
    lapangan_id: str = Field(..., min_length=3, max_length=30)
    tanggal: date
    jam_mulai: time
    jam_selesai: time
class BookingUpdate(BaseModel):
    lapangan_id: str
    tanggal: date
    jam_mulai: time
    jam_selesai: time
class BookingResponse(BaseModel):
    id: str
    nama_pemesan: str
    lapangan_id: str
    tanggal: str
    jam_mulai: str
    jam_selesai: str
    durasi_jam: float
    total_harga: float
    status: str
class FeedbackAnalysis(BaseModel):
    sentiment: str = Field(..., description="POSITIF, NEGATIF, atau NETRAL")
    skor_kepercayaan: float = Field(..., ge=0, le=1)
    topik_utama: list[str] = Field(default_factory=list)
    rekomendasi_tindakan: str = Field(..., min_length=5)
    sumber: str = "utama"
class FeedbackCreate(BaseModel):
    booking_id: str
    teks_feedback: str = Field(..., min_length=5)
