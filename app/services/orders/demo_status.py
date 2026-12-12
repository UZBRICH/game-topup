"""Allowed lifecycle transitions for persisted demo orders."""

DEMO_ORDER_TRANSITIONS: dict[str, frozenset[str]] = {
    "demo_created": frozenset({"demo_reviewing", "demo_cancelled"}),
    "demo_reviewing": frozenset({"demo_completed", "demo_cancelled"}),
    "demo_completed": frozenset(),
    "demo_cancelled": frozenset(),
}


def can_transition_demo_order(current: str, target: str) -> bool:
    """Return whether a demo order may move to the requested next state."""
    return target in DEMO_ORDER_TRANSITIONS.get(current, frozenset())
