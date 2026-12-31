"""Which status changes are allowed. Everything not listed here is refused."""

PHYSICAL = {
    "CONFIRM": ({"CAPTURED"}, "CONFIRMED"),
    "SCHEDULE": ({"CONFIRMED"}, "SCHEDULED"),
    "ACTUALIZE": ({"SCHEDULED"}, "ACTUALIZED"),
    "INVOICE": ({"ACTUALIZED"}, "INVOICED"),
    "SETTLE": ({"INVOICED"}, "SETTLED"),
    "AMEND": ({"CAPTURED", "CONFIRMED", "SCHEDULED"}, "CAPTURED"),
    "CANCEL": ({"CAPTURED", "CONFIRMED", "SCHEDULED"}, "CANCELLED"),
}
# Futures and swaps have no barrels to move, so they go straight from confirmation to settlement.
FINANCIAL = {
    "CONFIRM": ({"CAPTURED"}, "CONFIRMED"),
    "SETTLE": ({"CONFIRMED"}, "SETTLED"),
    "AMEND": ({"CAPTURED", "CONFIRMED"}, "CAPTURED"),
    "CANCEL": ({"CAPTURED", "CONFIRMED"}, "CANCELLED"),
}


class LifecycleError(ValueError):
    pass


def next_status(deal_type: str, status: str, action: str) -> str:
    rules = PHYSICAL if deal_type == "PHYSICAL" else FINANCIAL
    if action not in rules:
        raise LifecycleError(f"{action} does not apply to a {deal_type} deal")
    allowed_from, new = rules[action]
    if status not in allowed_from:
        raise LifecycleError(f"cannot {action} a {status} trade")
    return new
