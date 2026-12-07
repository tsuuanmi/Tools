"""Validate and minimize locally supplied SKU reports."""
from __future__ import annotations

import re

SKU_RE = re.compile(r"^g1\.[a-z0-9][a-z0-9._-]{2,127}$")
ID_RE = re.compile(r"^[A-Za-z0-9._-]{1,128}$")
PERIOD_RE = re.compile(r"^P(?:\d+[YMWD]){1,4}$")
CURRENCY_RE = re.compile(r"^[A-Z]{3}$")
MAX_SKUS = 10
MAX_OFFERS = 100
MAX_PHASES = 12


def validate_skus(values: list[str]) -> list[str]:
    if not values or len(values) > MAX_SKUS:
        raise ValueError("Select between 1 and 10 explicit product IDs")
    checked = []
    for value in values:
        if not isinstance(value, str) or not SKU_RE.fullmatch(value):
            raise ValueError("Invalid product ID: use g1. followed by letters, digits, dots, _ or -")
        if value not in checked:
            checked.append(value)
    return checked


def _id(value: object) -> str:
    return value if isinstance(value, str) and ID_RE.fullmatch(value) else ""


def _price(value: object) -> str | None:
    if isinstance(value, bool):
        return None
    value = str(value)
    if not value.isascii() or not value.isdecimal() or len(value) > 18:
        return None
    return str(int(value))


def _number(value: object) -> int | None:
    if isinstance(value, bool) or not isinstance(value, (int, str)):
        return None
    value = str(value)
    if not value.isascii() or not value.isdecimal() or len(value) > 5:
        return None
    return int(value)


def sanitize_offers(raw: object, requested: list[str], *,
                    returned_skus: tuple[str, ...] = (),
                    no_offer_skus: tuple[str, ...] = (),
                    truncated: bool = False) -> dict:
    """Only allow safe IDs and complete phases; drop any token/account fields."""
    requested = validate_skus(requested)
    if not isinstance(raw, list):
        raise ValueError("Invalid offer response")
    offers = []
    seen = set()
    observed_products = set(requested).intersection(returned_skus)
    products_without_offers = set(requested).intersection(no_offer_skus)
    observed_products.update(products_without_offers)
    rejected_products = set()
    for row in raw[:MAX_OFFERS]:
        if not isinstance(row, dict):
            continue
        product = row.get("sku")
        if product not in requested:
            continue
        observed_products.add(product)
        if row.get("no_offers") is True:
            products_without_offers.add(product)
            continue
        offer = _id(row.get("offer_id"))
        base_plan = _id(row.get("base_plan_id"))
        # Subscription offers may have an empty offer ID for base plans.
        if not base_plan or (row.get("offer_id") not in ("", None) and not offer):
            rejected_products.add(product)
            continue
        phases = []
        supplied = row.get("phases")
        if not isinstance(supplied, list) or not 1 <= len(supplied) <= MAX_PHASES:
            rejected_products.add(product)
            continue
        for ph in supplied:
            if not isinstance(ph, dict):
                continue
            micros = _price(ph.get("price_amount_micros"))
            currency = ph.get("currency")
            period = ph.get("billing_period")
            if (micros is None or not isinstance(currency, str) or
                    not CURRENCY_RE.fullmatch(currency) or
                    not isinstance(period, str) or not PERIOD_RE.fullmatch(period)):
                continue
            phases.append({
                "price_amount_micros": micros,
                "currency": currency,
                "billing_period": period,
                "billing_cycle_count": _number(ph.get("billing_cycle_count")),
                "recurrence_mode": _number(ph.get("recurrence_mode")),
            })
        if len(phases) != len(supplied):
            rejected_products.add(product)
            continue
        key = (product, base_plan, offer)
        if key in seen:
            continue
        seen.add(key)
        offers.append({
            "sku": product, "offer_id": offer, "base_plan_id": base_plan,
            "phases": phases,
            "eligibility_verified": False, "subscription_active_verified": False,
        })
    valid_products = {row["sku"] for row in offers}
    unusable = rejected_products | (observed_products - valid_products - products_without_offers)
    return {
        "status": ("observed" if offers else "unusable_metadata" if unusable
                   else "no_offers" if products_without_offers else "not_returned"),
        "items": offers,
        "requested_skus": requested,
        "missing_skus": [sku for sku in requested if sku not in observed_products],
        "no_offer_skus": [sku for sku in requested if sku in products_without_offers],
        "unusable_skus": [sku for sku in requested if sku in unusable],
        "truncated": truncated or len(raw) > MAX_OFFERS,
        # Device-bound metadata is not proof of the active Play profile.
        "account_binding_verified": False,
        "eligibility_verified": False,
        "subscription_active_verified": False,
    }

