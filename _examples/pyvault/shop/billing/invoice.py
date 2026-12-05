"""Invoices: lines, discounts and totals."""
from shop.models import Customer, Product


def discount(customer):
    """10% off for VIP customers."""
    return 0.10 if customer.vip else 0.0


class Invoice:
    def __init__(self, customer):
        self.customer = customer
        self.lines = []

    def add(self, product, units=1):
        self.lines.append((product, units))

    def total(self):
        """Sum of the lines, less the customer's discount."""
        gross = sum(p.price * u for p, u in self.lines)
        return round(gross * (1 - discount(self.customer)))


class CreditNote(Invoice):
    """An invoice that gives money back."""

    def total(self):
        return -super().total()
