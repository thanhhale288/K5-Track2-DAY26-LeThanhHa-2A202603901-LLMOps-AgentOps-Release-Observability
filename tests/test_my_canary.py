"""Test của riêng tôi cho B1 (canary sticky) và B2 (psi)."""

from lab.canary import StickyRouter
from lab.drift import distribution, drift_level, psi


def test_assignment_is_sticky_when_percent_increases():
    r = StickyRouter()
    sessions = [f"S{i}" for i in range(200)]
    r.set_percent(5)
    first = {s: r.assign(s) for s in sessions}
    assert "stable" in first.values()
    for pct in (25, 50, 100):
        r.set_percent(pct)
        # Nếu assign bốc thăm lại mỗi lượt thì session stable sẽ bị đổi sang canary khi tăng tỉ lệ.
        assert {s: r.assign(s) for s in sessions} == first


def test_new_sessions_follow_current_percent_and_ended_sessions_are_released():
    r = StickyRouter()
    r.set_percent(100)
    assert r.assign("new-1") == "canary"
    r.end_session("new-1")
    r.set_percent(0)
    assert r.assign("new-1") == "stable"  # session mới sau khi đóng ticket cũ


def test_abort_drains_canary_sessions_and_routes_new_to_stable():
    r = StickyRouter()
    r.set_percent(100)
    for s in ("b", "a", "c"):
        r.assign(s)
    assert r.abort() == ["a", "b", "c"]
    assert r.canary_percent == 0 and r.aborted
    assert r.assign("a") == "canary"   # session cũ giữ cohort để drain
    assert r.assign("zzz") == "stable"  # session mới đi stable


def test_psi_identical_is_zero_and_shift_is_flagged():
    e = {"giao_tre": 0.5, "hang_hong": 0.5}
    assert psi(e, e) == 0
    shifted = {"giao_tre": 0.1, "hang_hong": 0.9}
    assert drift_level(psi(e, shifted)) == "drift"
    assert abs(sum(distribution([{"gold": {"category": "khac"}}]).values()) - 1) < 1e-9
