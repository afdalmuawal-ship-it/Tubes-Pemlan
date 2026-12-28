import pytest
from discounts import NoDiscount, MemberDiscount
from payment_system import CheckoutService, SimulatedPaymentGateway, CashPayment

@pytest.mark.parametrize("gateway", [SimulatedPaymentGateway(), CashPayment()])
def test_gateway_dapat_diganti(gateway):
    assert CheckoutService(gateway).complete_booking_payment("B-1", 1000)

@pytest.mark.parametrize("diskon", [NoDiscount(), MemberDiscount()])
def test_kontrak_diskon(diskon):
    assert 0 <= diskon.calculate(100000) <= 100000

def test_nominal_tidak_valid():
    with pytest.raises(ValueError):
        CheckoutService(CashPayment()).complete_booking_payment("B-1", 0)
