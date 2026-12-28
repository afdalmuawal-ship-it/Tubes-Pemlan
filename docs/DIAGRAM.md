## Use Case
```mermaid
flowchart LR
  P([Penyewa]) --> A(Lihat lapangan) & B(Buat/ubah/batalkan booking) & C(Bayar) & D(Kirim ulasan)
  K([Pengelola]) --> E(Dashboard dan laporan) & F(Audit log) & G(Monitoring real-time)
```
## Class Diagram
```mermaid
classDiagram
  class ILapanganManager { <<abstract>> +tambah_lapangan() +ambil_semua_lapangan() }
  class IDiscountStrategy { <<abstract>> +calculate() }
  class IPaymentGateway { <<abstract>> +process_payment() }
  class IAIEvaluator { <<abstract>> +evaluate() }
  class IAIServiceAdapter { <<abstract>> +analisa_feedback() }
  class ILogTracker { <<abstract>> +record_log() +get_frequency_by_status() }
  ILapanganManager <|-- MemoryLapanganManager
  IDiscountStrategy <|-- NoDiscount
  IDiscountStrategy <|-- MemberDiscount
  IPaymentGateway <|-- SimulatedPaymentGateway
  IPaymentGateway <|-- CashPayment
  IAIEvaluator <|-- MockAIEvaluator
  IAIServiceAdapter <|-- MockAIServiceAdapter
  IAIServiceAdapter <|-- CloudVendorAIAdapter
  IAIServiceAdapter <|-- ResilientAIAdapter
  ILogTracker <|-- MemoryLogTracker
  CheckoutService --> IPaymentGateway
  EvaluationService --> IAIEvaluator
  BookingFeedbackService --> IAIServiceAdapter
```
