import pytest

from app.services.orders.demo_status import can_transition_demo_order


@pytest.mark.parametrize(
    ("current", "target"),
    [
        ("demo_created", "demo_reviewing"),
        ("demo_created", "demo_cancelled"),
        ("demo_reviewing", "demo_completed"),
        ("demo_reviewing", "demo_cancelled"),
    ],
)
def test_demo_order_allows_forward_lifecycle_transitions(current, target):
    assert can_transition_demo_order(current, target)


@pytest.mark.parametrize(
    ("current", "target"),
    [
        ("demo_created", "demo_completed"),
        ("demo_reviewing", "demo_created"),
        ("demo_completed", "demo_reviewing"),
        ("demo_completed", "demo_cancelled"),
        ("demo_cancelled", "demo_reviewing"),
        ("unknown", "demo_created"),
    ],
)
def test_demo_order_rejects_skipped_or_terminal_transitions(current, target):
    assert not can_transition_demo_order(current, target)
