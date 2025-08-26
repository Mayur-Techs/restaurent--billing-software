from dataclasses import dataclass
from typing import List, Dict


@dataclass
class LineItem:
item: str
qty: int
price: float


class BillingCalculator:
def __init__(self, gst_rate: float = 0.05):
self.gst_rate = gst_rate


def subtotal(self, cart: List[LineItem]) -> float:
return round(sum(li.qty * li.price for li in cart), 2)


def discount_amount(self, subtotal: float, discount_percent: float = 0.0) -> float:
if discount_percent < 0: discount_percent = 0
return round(subtotal * (discount_percent/100.0), 2)


def gst_amount(self, taxable: float) -> float:
return round(taxable * self.gst_rate, 2)


def grand_total(self, cart: List[LineItem], discount_percent: float = 0.0):
sub = self.subtotal(cart)
disc = self.discount_amount(sub, discount_percent)
taxable = max(sub - disc, 0)
gst = self.gst_amount(taxable)
total = round(taxable + gst, 2)
return {
"subtotal": sub,
"discount": disc,
"taxable": taxable,
"gst": gst,
"total": total,
}