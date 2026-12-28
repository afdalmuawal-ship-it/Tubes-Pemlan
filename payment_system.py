from contracts import IPaymentGateway
class SimulatedPaymentGateway(IPaymentGateway):
    def process_payment(self, amount):
        print(f"[Simulasi] Memproses pembayaran Rp{amount:,.0f}")
        return True
class CheckoutService:
    # DIP dan Manual Constructor Injection.
    def __init__(self, payment_gateway: IPaymentGateway):
        self._gateway = payment_gateway
    def complete_booking_payment(self, booking_id, amount):
        if amount <= 0: raise ValueError("Nominal pembayaran tidak valid!")
        return self._gateway.process_payment(amount)
class CashPayment(IPaymentGateway):
    def process_payment(self, amount):
        print(f"[Tunai] Menerima pembayaran Rp{amount:,.0f}")
        return True
