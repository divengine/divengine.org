"""The things a shop sells and the people who buy them."""


class Product:
    """Something for sale, with a price in cents."""

    def __init__(self, name, price):
        self.name = name
        self.price = price


class Customer:
    def __init__(self, name, vip=False):
        self.name = name
        self.vip = vip
