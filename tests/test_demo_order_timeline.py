from datetime import datetime, timezone
from types import SimpleNamespace
from uuid import uuid4

from app.services.orders.demo_timeline import build_demo_order_timelines


def test_timeline_contains_creation_and_status_changes_in_chronological_order():
    order_id = uuid4()
    order = SimpleNamespace(
        id=order_id,
        created_at=datetime(2026, 12, 1, 10, 0, tzinfo=timezone.utc),
    )
    log = SimpleNamespace(
        target_id=order_id,
        action="demo_order_status_changed",
        details={
            "from": "demo_created",
            "to": "demo_reviewing",
            "changed_at": "2026-12-01T10:05:00+00:00",
        },
    )

    timeline = build_demo_order_timelines([order], [log])[str(order_id)]

    assert [event["type"] for event in timeline] == ["created", "status_changed"]
    assert timeline[0]["to_status"] == "demo_created"
    assert timeline[1]["from_status"] == "demo_created"
    assert timeline[1]["to_status"] == "demo_reviewing"
    assert timeline[1]["at"] == "2026-12-01T10:05:00+00:00"


def test_timeline_does_not_attach_another_orders_audit_events():
    first_id, second_id = uuid4(), uuid4()
    first = SimpleNamespace(
        id=first_id,
        created_at=datetime(2026, 12, 1, 10, 0, tzinfo=timezone.utc),
    )
    second = SimpleNamespace(
        id=second_id,
        created_at=datetime(2026, 12, 1, 11, 0, tzinfo=timezone.utc),
    )
    log = SimpleNamespace(
        target_id=first_id,
        action="demo_order_status_changed",
        details={
            "from": "demo_created",
            "to": "demo_cancelled",
            "changed_at": "2026-12-01T10:05:00+00:00",
        },
    )

    timelines = build_demo_order_timelines([first, second], [log])

    assert len(timelines[str(first_id)]) == 2
    assert len(timelines[str(second_id)]) == 1
    assert timelines[str(second_id)][0]["type"] == "created"


def test_timeline_ignores_legacy_or_malformed_audit_rows():
    order_id = uuid4()
    order = SimpleNamespace(
        id=order_id,
        created_at=datetime(2026, 12, 1, 10, 0, tzinfo=timezone.utc),
    )
    legacy_log = SimpleNamespace(
        target_id=order_id,
        action="demo_order_status_changed",
        details={"from": "demo_created", "to": "demo_completed"},
    )

    timeline = build_demo_order_timelines([order], [legacy_log])[str(order_id)]

    assert len(timeline) == 1
    assert timeline[0]["type"] == "created"
