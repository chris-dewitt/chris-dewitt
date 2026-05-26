"""Aliveness Phase F (Bax depth) + Phase G (Landing & corridor) tests."""
from __future__ import annotations

import os
import random
from pathlib import Path
from types import SimpleNamespace

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
pygame.init()

from core.event_bus import (bus, EVT_BAX_SPEAK, EVT_SECTOR_START,
                            EVT_CLOSE_CALL, EVT_TERMINAL_OPEN,
                            EVT_TERMINAL_CLOSE, EVT_DOCK_CONTROL,
                            EVT_CORRIDOR_SHORTCUT, EVT_CORRIDOR_PRESSURE,
                            EVT_BAX_HARMONICA, EVT_HULL_CRITICAL)
from bax.bax import Bax, _SILENCE_BREAKER
from roguelite.meta_progression import MetaProgression


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _meta_path(name: str) -> Path:
    path = Path("data/saves") / f"test_phase_fg_{name}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def _fresh_meta(name: str) -> MetaProgression:
    path = _meta_path(name)
    path.unlink(missing_ok=True)
    return MetaProgression(save_path=path)


def _ship_stub(speed: float = 100.0, hull_pct: float = 1.0) -> SimpleNamespace:
    body = SimpleNamespace(speed=lambda: speed)
    return SimpleNamespace(body=body, hull_pct=hull_pct, cargo=None)


def _capture_bax_lines() -> tuple[list[str], callable]:
    lines: list[str] = []
    def _on(line="", **_):
        lines.append(line)
    bus.subscribe(EVT_BAX_SPEAK, _on)
    def _cleanup():
        bus.unsubscribe(EVT_BAX_SPEAK, _on)
    return lines, _cleanup


# ---------------------------------------------------------------------------
# Phase F — MetaProgression additions
# ---------------------------------------------------------------------------

def test_player_style_counters_persist_and_dominate():
    meta = _fresh_meta("style")
    meta.increment_player_style("bribe")
    meta.increment_player_style("bribe")
    meta.increment_player_style("bribe")
    meta.increment_player_style("exploit")
    assert meta.dominant_player_style() == "bribe"

    # Round-trip through disk
    reloaded = MetaProgression(save_path=_meta_path("style"))
    assert reloaded.player_style["bribe"] == 3
    # Tie-ish noise: don't fire a dominant style line when leads are too small.
    reloaded.increment_player_style("exploit")
    reloaded.increment_player_style("exploit")
    assert reloaded.dominant_player_style() == ""


def test_npc_encounter_counter_and_theme_seen():
    meta = _fresh_meta("encounters")
    assert meta.npc_encounter_count("gary") == 0
    meta.increment_npc_encounter("gary")
    meta.increment_npc_encounter("gary")
    assert meta.npc_encounter_count("gary") == 2

    assert meta.has_seen_theme("frozen_trail") is False
    assert meta.mark_theme_seen("frozen_trail") is True
    assert meta.has_seen_theme("frozen_trail") is True
    # Reload to confirm persistence.
    reloaded = MetaProgression(save_path=_meta_path("encounters"))
    assert reloaded.npc_encounter_count("gary") == 2
    assert reloaded.has_seen_theme("frozen_trail") is True


# ---------------------------------------------------------------------------
# Phase F.1 — Silence breaker
# ---------------------------------------------------------------------------

def test_bax_silence_breaker_fills_dead_air():
    meta = _fresh_meta("silence")
    ship = _ship_stub(speed=100.0)
    bax  = Bax(ship, meta)
    # Bypass the run-start grace period so the silence breaker can fire.
    bax._grace_t = 0.0
    # Force quiet: no ambient idle and no contextual line yet.
    bax._idle_cd  = 999.0
    bax._ctx_cd   = 999.0
    bax._silence_t = 0.0

    lines, cleanup = _capture_bax_lines()
    try:
        # 21s of dead air → at least one silence-breaker should fire.
        for _ in range(22):
            bax.update(1.0)
        # The line should come from the silence-breaker pool.
        assert any(ln in _SILENCE_BREAKER for ln in lines), lines
    finally:
        cleanup()
        bax.unsubscribe_all()


# ---------------------------------------------------------------------------
# Phase F.2 — Cargo opinions
# ---------------------------------------------------------------------------

def test_bax_cargo_opinion_fires_once_per_cargo_per_run():
    meta = _fresh_meta("cargo_op")
    ship = _ship_stub(speed=100.0)
    bax  = Bax(ship, meta)
    lines, cleanup = _capture_bax_lines()
    try:
        bus.emit(EVT_SECTOR_START, sector_num=1,
                 cargo_type="EpistemologicalShrooms", theme="compliance")
        # Second sector should NOT fire the cargo opinion again.
        bax._speak_cd = 0.0
        bus.emit(EVT_SECTOR_START, sector_num=2,
                 cargo_type="EpistemologicalShrooms", theme="compliance")
        shroom_lines = [ln for ln in lines if "Shrooms" in ln and "Lovely" in ln]
        assert len(shroom_lines) == 1, shroom_lines
    finally:
        cleanup()
        bax.unsubscribe_all()


# ---------------------------------------------------------------------------
# Phase F.3 — Near-miss scaling commentary
# ---------------------------------------------------------------------------

def test_bax_close_call_tiered_by_distance():
    meta = _fresh_meta("close")
    ship = _ship_stub(speed=100.0)
    bax  = Bax(ship, meta)
    lines, cleanup = _capture_bax_lines()
    try:
        bax._grace_t  = 0.0
        # Far miss (40 px) → relaxed line.
        bax._t        = 100.0
        bax._ctx_last = {}
        bus.emit(EVT_CLOSE_CALL, distance=40.0)
        # Wait out the cooldown.
        bax._speak_cd = 0.0
        bax._t       = 200.0
        bax._ctx_last = {}
        # Deadly miss (<5 px) → near-silent ".../don't do that again."
        bus.emit(EVT_CLOSE_CALL, distance=2.0)
        deadly_match = any(("don't do that again" in ln.lower())
                           or ln.strip() == "..."
                           or "I'm not gonna say anything" in ln
                           for ln in lines)
        assert deadly_match, lines
    finally:
        cleanup()
        bax.unsubscribe_all()


# ---------------------------------------------------------------------------
# Phase F.4 — Auto-harmonica at <10% hull
# ---------------------------------------------------------------------------

def test_bax_auto_harmonica_fires_once_at_low_hull():
    meta = _fresh_meta("harm")
    ship = _ship_stub(speed=100.0, hull_pct=0.50)
    bax  = Bax(ship, meta)
    bax._grace_t = 0.0
    bax._idle_cd = 999.0
    bax._ctx_cd  = 999.0

    harm_events: list[str] = []
    def _on(reason="", **_):
        harm_events.append(reason)
    bus.subscribe(EVT_BAX_HARMONICA, _on)
    try:
        # Hull crosses 10% — harmonica should fire.
        ship.hull_pct = 0.08
        bax.update(0.1)
        # Drop further — no extra harmonica.
        ship.hull_pct = 0.05
        bax.update(0.1)
        assert harm_events == ["hull_panic"], harm_events
    finally:
        bus.unsubscribe(EVT_BAX_HARMONICA, _on)
        bax.unsubscribe_all()


# ---------------------------------------------------------------------------
# Phase F.5 — Bax learns the player
# ---------------------------------------------------------------------------

def test_terminal_close_bumps_player_style_counter():
    meta = _fresh_meta("learn")
    ship = _ship_stub(speed=100.0)
    bax  = Bax(ship, meta)
    try:
        bus.emit(EVT_TERMINAL_CLOSE, outcome="release",
                 path="BRIBE [800 cr]", npc="GARY PRUITT")
        bus.emit(EVT_TERMINAL_CLOSE, outcome="exploit",
                 path="SQL INJECTION", npc="SANDRA VEGA-MARSH")
        bus.emit(EVT_TERMINAL_CLOSE, outcome="release",
                 path="GARY HISTORY", npc="SANDRA VEGA-MARSH")
        assert meta.player_style.get("bribe", 0) == 1
        assert meta.player_style.get("exploit", 0) == 1
        assert meta.player_style.get("sympathy", 0) == 1
    finally:
        bax.unsubscribe_all()


# ---------------------------------------------------------------------------
# Phase F.6 — NPC recognition by clone count
# ---------------------------------------------------------------------------

def test_npc_recognition_tier_advances_with_clone_count():
    meta = _fresh_meta("rec")
    ship = _ship_stub(speed=100.0)
    bax  = Bax(ship, meta)
    lines, cleanup = _capture_bax_lines()
    try:
        # No recognition before clone 3.
        bus.emit(EVT_TERMINAL_OPEN, npc="gary")
        # Advance clone count to 3.
        meta._data["clone_count"] = 3
        bax._speak_cd = 0.0
        # Reset the recognition gate so it can re-fire on the next encounter.
        bus.emit(EVT_TERMINAL_OPEN, npc="gary")
        recog = [ln for ln in lines
                 if "Gary AGAIN" in ln or "thing about you" in ln]
        assert recog, lines
        # Counter persisted.
        assert meta.npc_encounter_count("gary") >= 2
    finally:
        cleanup()
        bax.unsubscribe_all()


# ---------------------------------------------------------------------------
# Phase F.7 — Sector theme first-entry commentary
# ---------------------------------------------------------------------------

def test_theme_commentary_fires_once_then_persists():
    meta = _fresh_meta("themes")
    ship = _ship_stub(speed=100.0)
    bax  = Bax(ship, meta)
    lines, cleanup = _capture_bax_lines()
    try:
        bus.emit(EVT_SECTOR_START, sector_num=1,
                 cargo_type=None, theme="frozen_trail")
        # New Bax instance, fresh run, same save — theme line should NOT repeat.
        bax.unsubscribe_all()
        bax2 = Bax(ship, meta)
        before = len([ln for ln in lines if "Frozen Trail" in ln])
        bus.emit(EVT_SECTOR_START, sector_num=1,
                 cargo_type=None, theme="frozen_trail")
        after = len([ln for ln in lines if "Frozen Trail" in ln])
        bax2.unsubscribe_all()
        assert after == before
        assert meta.has_seen_theme("frozen_trail")
    finally:
        cleanup()


# ---------------------------------------------------------------------------
# Phase G.2 — Dock control radio
# ---------------------------------------------------------------------------

def test_dock_control_irregularity_tightens_landing_window(monkeypatch):
    from delivery.delivery_sequence import DeliverySequence
    # Force the random irregularity coin to land on TRUE.
    monkeypatch.setattr("delivery.delivery_sequence.random.random",
                        lambda: 0.1)
    monkeypatch.setattr("delivery.delivery_sequence.random.choice",
                        lambda seq: seq[0])

    events: list[dict] = []
    def _on(**payload):
        events.append(payload)
    bus.subscribe(EVT_DOCK_CONTROL, _on)
    try:
        ds = DeliverySequence(meta=SimpleNamespace(is_hardcore=False),
                              chapter=1, ship=None)
        # Force the ship out of the auto-align cone so the approach phase
        # doesn't end before the dock-control trigger fires.
        ds._ship_angle = -50.0
        # Drive the approach update past the 1.6s trigger. `update()` advances
        # the phase clock; `_update_approach` checks it.
        for _ in range(20):
            ds._ship_angle = -50.0   # keep us misaligned every frame
            ds.update(0.1)
            if ds._dock_control_fired:
                break
        assert ds._dock_control_fired, "Dock Control did not fire"
        assert ds._dock_irregularity is True
        # Tightened window should be narrower than the class defaults.
        assert (ds._DOCK_ZONE_HI - ds._DOCK_ZONE_LO) < 0.20
        # Event payload received.
        assert events and events[0].get("clearance") is False
    finally:
        bus.unsubscribe(EVT_DOCK_CONTROL, _on)


# ---------------------------------------------------------------------------
# Phase G.9 — Cargo mutators
# ---------------------------------------------------------------------------

def test_mutator_factory_maps_cargo_to_overlay():
    from delivery.corridor.mutators import (
        ShroomsMutator, BiohazardMutator, PaperworkMutator, make_mutator,
    )

    assert isinstance(make_mutator("EpistemologicalShrooms"), ShroomsMutator)
    assert isinstance(make_mutator("SchrodingerVIP"),         BiohazardMutator)
    assert isinstance(make_mutator("SentientPaperwork"),      PaperworkMutator)
    # Archive (clean baseline) has no mutator.
    assert make_mutator("AcousticArchive") is None
    assert make_mutator(None) is None


def test_corridor_attaches_mutator_for_shrooms_cargo():
    from delivery.corridor import make_corridor
    from delivery.corridor.mutators import ShroomsMutator
    from cargo.epi_shrooms import EpistemologicalShrooms

    cargo    = EpistemologicalShrooms()
    corridor = make_corridor(2, hardcore=False, meta=None, cargo=cargo)
    assert isinstance(corridor.mutator, ShroomsMutator)

    # update() and draw_overlay() should not blow up across a few seconds.
    surf = corridor.get_surface()
    for _ in range(6):
        corridor.update(0.5)
    corridor.draw(None, 0, 0)


# ---------------------------------------------------------------------------
# Phase G.10 — Time pressure
# ---------------------------------------------------------------------------

def test_corridor_time_pressure_emits_event_and_decrements():
    from delivery.corridor import make_corridor

    events: list[dict] = []
    def _on(kind="", seconds_left=0.0, **_):
        events.append({"kind": kind, "secs": seconds_left})
    bus.subscribe(EVT_CORRIDOR_PRESSURE, _on)

    try:
        corridor = make_corridor(1, hardcore=False, meta=None,
                                 cargo=None, time_pressure=True)
        assert corridor.pressure_kind == "ATMOSPHERE LEAK"
        assert corridor.pressure_total > 0
        # Three ticks of update — should drop pressure_t and emit at least
        # three events.
        for _ in range(3):
            corridor.update(0.5)
        assert corridor.pressure_t < corridor.pressure_total
        assert len(events) >= 3
        assert all(e["kind"] == "ATMOSPHERE LEAK" for e in events)
    finally:
        bus.unsubscribe(EVT_CORRIDOR_PRESSURE, _on)


# ---------------------------------------------------------------------------
# Phase G.6 / G.7 — Corridor elements wiring
# ---------------------------------------------------------------------------

def test_chapter1_corridor_has_wall_note_and_shortcut():
    from delivery.corridor import make_corridor
    from delivery.corridor.elements import WallNote, Shortcut

    corridor = make_corridor(1, hardcore=False, meta=None)
    found_note = False
    found_shortcut = False
    for room in corridor.rooms:
        for el in room.elements:
            if isinstance(el, WallNote):
                found_note = True
            if isinstance(el, Shortcut):
                found_shortcut = True
    assert found_note, "G.6 expects a WallNote in chapter 1"
    assert found_shortcut, "G.7 expects a Shortcut in chapter 1"


def test_shortcut_debits_credits_and_warps():
    from delivery.corridor import make_corridor
    from delivery.corridor.elements import Shortcut

    corridor = make_corridor(1, hardcore=False, meta=None)
    # Find the chapter-1 shortcut and credit the player up.
    sc = None
    for room in corridor.rooms:
        for el in room.elements:
            if isinstance(el, Shortcut):
                sc = el
                break
        if sc:
            break
    assert sc is not None
    corridor._credits = sc.cost + 100   # ensure affordability
    # Park the player right next to it.
    corridor._px      = sc.x
    corridor._room_idx = corridor.rooms.index(
        next(r for r in corridor.rooms if sc in r.elements))
    before_credits = corridor._credits
    before_x       = corridor._px

    fired: list[dict] = []
    def _on(**payload):
        fired.append(payload)
    bus.subscribe(EVT_CORRIDOR_SHORTCUT, _on)
    try:
        assert corridor._try_use_shortcut() is True
        assert sc.used is True
        assert corridor._credits == before_credits - sc.cost
        assert corridor._px >= sc.skip_to_x
        assert fired and fired[0]["npc_id"] == sc.npc_id
    finally:
        bus.unsubscribe(EVT_CORRIDOR_SHORTCUT, _on)


if __name__ == "__main__":
    import pytest
    pytest.main([__file__, "-v"])
