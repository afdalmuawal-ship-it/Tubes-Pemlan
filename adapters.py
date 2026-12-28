from contracts import IAIServiceAdapter
from schemas import FeedbackAnalysis
class MockAIServiceAdapter(IAIServiceAdapter):
    def analisa_feedback(self, teks_feedback):
        negative = any(k in teks_feedback.lower() for k in ["kecewa","buruk","kotor","rusak","lambat"])
        return FeedbackAnalysis(sentiment="NEGATIF" if negative else "POSITIF",
            skor_kepercayaan=0.92,
            topik_utama=["Kondisi Lapangan","Pelayanan"] if negative else ["Pengalaman Booking"],
            rekomendasi_tindakan="Periksa kondisi lapangan dan tindak lanjuti keluhan." if negative else "Pertahankan kualitas pelayanan.")
class CloudVendorAIAdapter(IAIServiceAdapter):
    # Adapter vendor simulasi sesuai contoh modul, tidak menghubungi layanan eksternal.
    def __init__(self, api_key):
        if not api_key: raise ValueError("Kunci API vendor tidak boleh kosong!")
        self._api_key=api_key
    def analisa_feedback(self, teks_feedback):
        print(f"[CloudVendorAdapter] Kredensial: {self._api_key[:3]}***")
        return FeedbackAnalysis(sentiment="NETRAL",skor_kepercayaan=0.88,
            topik_utama=["Fasilitas Lapangan"],rekomendasi_tindakan="Evaluasi fasilitas secara berkala.")
