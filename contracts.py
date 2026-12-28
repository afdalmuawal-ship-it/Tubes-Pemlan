from abc import ABC, abstractmethod
class ILapanganManager(ABC):
    @abstractmethod
    def tambah_lapangan(self, item): pass
    @abstractmethod
    def ambil_semua_lapangan(self): pass
    @abstractmethod
    def rekap_jenis_olahraga(self): pass
    @abstractmethod
    def hitung_frekuensi_olahraga(self): pass
class IDiscountStrategy(ABC):
    @abstractmethod
    def calculate(self, total_amount: float) -> float: pass
class IPaymentGateway(ABC):
    @abstractmethod
    def process_payment(self, amount: float) -> bool: pass
class IAIServiceAdapter(ABC):
    @abstractmethod
    def analisa_feedback(self, teks_feedback: str): pass
