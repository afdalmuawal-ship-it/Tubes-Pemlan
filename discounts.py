from contracts import IDiscountStrategy
class NoDiscount(IDiscountStrategy):
    def calculate(self, total_amount): return 0.0
class MemberDiscount(IDiscountStrategy):
    def calculate(self, total_amount): return total_amount * 0.05
