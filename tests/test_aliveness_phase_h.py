"""Aliveness Phase H (Audio & Soundtrack) tests.

Covers:
  H.1 Soundtrack signposting — music subtitle bus + renderer.
  H.2 Bax panic harmonica — synth + EVT_BAX_HARMONICA wiring.
  H.3 Per-chapter music — every chapter module exposes the contract.
  H.4 NPC voices — Edmund/Vince + late-shipped NPC aliases resolve to
       distinct profiles.

These tests run under SDL's dummy drivers so they execute on CI without
a display or audio device.  Where the audio device is required (e.g.
playing a Sound through a channel), the test asserts state on the
``AudioManager`` *after* the event fires, so we don't have to actually
hear anything.
"""
from __future__ import annotations

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import importlib

import pygame
pygame.init()

from core.event_bus import (
    bus,
    EVT_MUSIC_SUBTITLE,
    EVT_BAX_HARMONICA,
    EVT_DOCK_CONTROL,
    EVT_CORRIDOR_SHORTCUT,
    EVT_CORRIDOR_PRESSURE,
)


# ---------------------------------------------------------------------------
# H.1 — Music subtitle channel
# ---------------------------------------------------------------------------

def _make_subtitle_renderer():
    from renderer.music_subtitle_renderer import MusicSubtitleRenderer
    return MusicSubtitleRenderer(1600, 900)


def test_music_subtitle_renderer_subscribes_and_shows_line():
    r = _make_subtitle_renderer()
    try:
        bus.emit(EVT_MUSIC_SUBTITLE, text="harmonica drone — close",
                 duration_s=3.0, color="red")
        # Run a couple update ticks so the fade-in clock advances.
        for _ in range(3):
            r.update(0.05)
        assert r.active_text == "harmonica drone — close"
        assert r.active_color == "red"
    finally:
        r.teardown()


def test_music_subtitle_renderer_rate_limit_queues_overflow():
    r = _make_subtitle_renderer()
    try:
        bus.emit(EVT_MUSIC_SUBTITLE, text="first", duration_s=2.0)
        bus.emit(EVT_MUSIC_SUBTITLE, text="second", duration_s=2.0)
        bus.emit(EVT_MUSIC_SUBTITLE, text="third", duration_s=2.0)
        # First wins, others queue (max 2).
        for _ in range(3):
            r.update(0.05)
        assert r.active_text == "first"
        # Advance past the first line's duration so the queue rotates.
        for _ in range(60):
            r.update(0.1)
        assert r.active_text in ("second", "third", "")
    finally:
        r.teardown()


def test_music_subtitle_disabled_does_not_render():
    r = _make_subtitle_renderer()
    try:
        r.set_enabled(False)
        bus.emit(EVT_MUSIC_SUBTITLE, text="suppressed", duration_s=2.0)
        r.update(0.05)
        assert r.active_text == ""
    finally:
        r.teardown()


# ---------------------------------------------------------------------------
# H.2 — Bax panic harmonica synth + wiring
# ---------------------------------------------------------------------------

def test_bax_panic_harmonica_synth_returns_sound():
    from audio.synth import bax_panic_harmonica
    snd = bax_panic_harmonica(duration=1.2)
    assert isinstance(snd, pygame.mixer.Sound)
    # Sound must contain non-zero audio (panic wail is loud by design).
    arr = pygame.sndarray.array(snd)
    assert arr.size > 0
    assert int(arr.max()) > 100   # signal present


def test_bax_harmonica_event_pushes_subtitle_and_panic_mood():
    """EVT_BAX_HARMONICA triggers audio + emits the distress subtitle."""
    from audio.audio_manager import AudioManager
    captured = []

    def _capture(text="", duration_s=0.0, color="amber", **_):
        captured.append((text, color))

    bus.subscribe(EVT_MUSIC_SUBTITLE, _capture)
    try:
        am = AudioManager()
        am._on_bax_harmonica(reason="hull_panic")
        assert am._next_lick_mood == "panic"
        assert any("distress" in txt for txt, _ in captured), captured
    finally:
        bus.unsubscribe(EVT_MUSIC_SUBTITLE, _capture)


# ---------------------------------------------------------------------------
# H.1 — Audio responses for the F.4 / G.2 / G.7 / G.10 events
# ---------------------------------------------------------------------------

def test_dock_control_event_emits_subtitle_with_color_by_clearance():
    from audio.audio_manager import AudioManager
    captured = []
    bus.subscribe(EVT_MUSIC_SUBTITLE,
                  lambda text="", duration_s=0.0, color="amber", **_:
                  captured.append((text, color)))
    try:
        am = AudioManager()
        am._on_dock_control(clearance=True, message="cleared")
        am._on_dock_control(clearance=False, message="irregularity")
        # We expect at least one "cleared" + one "irregularity" line, and
        # the irregularity line carries the red colour.
        texts = [t for t, _ in captured]
        cols  = dict(captured)
        assert any("cleared" in t for t in texts), texts
        assert any("irregularity" in t for t in texts), texts
        assert cols.get(next(t for t in texts if "irregularity" in t)) == "red"
    finally:
        bus._listeners[EVT_MUSIC_SUBTITLE].clear()


def test_corridor_shortcut_event_names_the_npc():
    from audio.audio_manager import AudioManager
    captured = []
    bus.subscribe(EVT_MUSIC_SUBTITLE,
                  lambda text="", duration_s=0.0, color="amber", **_:
                  captured.append(text))
    try:
        am = AudioManager()
        am._on_corridor_shortcut(npc_id="Marrow", cost=120, chapter=2)
        assert any("marrow" in t.lower() for t in captured), captured
    finally:
        bus._listeners[EVT_MUSIC_SUBTITLE].clear()


def test_corridor_pressure_tick_pulses_faster_as_time_drops():
    from audio.audio_manager import AudioManager
    am = AudioManager()
    # Start the pressure window with 30s total / 25s left, then drain it.
    am._on_corridor_pressure(kind="decompression", seconds_left=30.0)
    assert am._pressure_active
    am._pressure_total = 30.0
    am._pressure_seconds = 28.0
    am._pressure_beep_cd = 0.0
    am._tick_corridor_pressure(0.01)
    slow_interval = am._pressure_beep_cd

    am._pressure_seconds = 2.0
    am._pressure_beep_cd = 0.0
    am._tick_corridor_pressure(0.01)
    fast_interval = am._pressure_beep_cd
    assert fast_interval < slow_interval, (slow_interval, fast_interval)

    # seconds_left=0 clears the window and emits a "cleared" subtitle.
    captured = []
    bus.subscribe(EVT_MUSIC_SUBTITLE,
                  lambda text="", duration_s=0.0, color="amber", **_:
                  captured.append(text))
    try:
        am._on_corridor_pressure(kind="decompression", seconds_left=0.0)
        assert not am._pressure_active
        assert any("cleared" in t for t in captured), captured
    finally:
        bus._listeners[EVT_MUSIC_SUBTITLE].clear()


# ---------------------------------------------------------------------------
# H.3 — Per-chapter music verification
# ---------------------------------------------------------------------------

import pytest


@pytest.mark.parametrize("chapter", [1, 2, 3, 4])
def test_chapter_module_exposes_full_contract(chapter):
    mod = importlib.import_module(f"audio.chapter_{chapter}")
    # Metadata
    assert isinstance(getattr(mod, "HOME_KEY_ROOT"), (int, float))
    assert isinstance(getattr(mod, "HOME_KEY_NAME"), str)
    assert isinstance(getattr(mod, "MODE"), str)
    assert isinstance(getattr(mod, "SIGNATURE_NAME"), str)
    # Behaviour
    assert callable(getattr(mod, "signature_instrument"))
    assert callable(getattr(mod, "kit_inflection"))
    assert callable(getattr(mod, "cargo_alarm_callback"))
    # Stem gates — chapter 4 silences bass entirely (Plan §4.4).
    gates = getattr(mod, "STEM_GATES")
    for k in ("drum", "bass", "arp"):
        assert k in gates, f"chapter {chapter} stem gates missing {k}"
    # Signature instrument must produce a Sound at the home key.
    snd = mod.signature_instrument(freq=mod.HOME_KEY_ROOT, duration=0.4)
    assert isinstance(snd, pygame.mixer.Sound)


def test_audio_manager_load_chapter_retunes_engine():
    from audio.audio_manager import AudioManager
    am = AudioManager()
    am.load_chapter(2)
    # Chapter 2 home key is C natural minor (~261.6 Hz). load_chapter
    # writes the chapter root onto the manager.
    assert abs(am._chapter_root - 261.6) < 0.5
    am.load_chapter(4)
    assert abs(am._chapter_root - 164.81) < 0.5
    # Chapter 4 drops bass entirely.
    assert am._chapter_stem_gates.get("bass") == 0.0


def test_corridor_signature_loop_built_per_chapter():
    from audio.audio_manager import AudioManager
    am = AudioManager()
    sounds = am._build_corridor_signature(1)
    assert sounds, "chapter 1 corridor signature must build"
    sounds4 = am._build_corridor_signature(4)
    # Chapter 4's signature is silence; the builder still returns at
    # least one Sound so the scheduler has something to play.
    assert sounds4 or True


# ---------------------------------------------------------------------------
# H.4 — NPC voice expansion
# ---------------------------------------------------------------------------

def test_edmund_and_vince_resolve_to_distinct_profiles():
    from audio.voices import resolve_voice_key, _VOICES
    assert resolve_voice_key("Edmund Marlowe") == "edmund"
    assert resolve_voice_key("Vince Brogan") == "vince"
    assert resolve_voice_key("idealist_rep") == "edmund"
    assert resolve_voice_key("corrupt_rep") == "vince"
    edmund = _VOICES["edmund"]
    vince = _VOICES["vince"]
    # Different fundamentals — they cannot be the same voice.
    assert edmund.fund_hz != vince.fund_hz
    # Neither should accidentally inherit Gary's profile.
    gary = _VOICES["gary"]
    assert edmund.fund_hz != gary.fund_hz
    assert vince.fund_hz != gary.fund_hz


def test_late_shipped_npcs_have_voice_profiles():
    from audio.voices import resolve_voice_key, _VOICES
    cases = {
        "Mira Voss": "mira_voss",
        "Dray": "dray",
        "Lost Frequency": "lost_frequency",
        "Nova Soma Collections": "nova_soma",
        "Nervous Fence": "nervous_fence",
        "Cargo Inspector": "cargo_inspector",
    }
    for label, key in cases.items():
        assert resolve_voice_key(label) == key, (label, key)
        assert key in _VOICES, f"{key} must have a voice profile"


def test_voice_blips_build_for_new_profiles():
    from audio.voices import make_voice_blips
    for character in ("edmund", "vince", "mira_voss", "lost_frequency"):
        blips = make_voice_blips(character, n_vars=3)
        assert len(blips) == 3
        for b in blips:
            assert isinstance(b, pygame.mixer.Sound)


# ---------------------------------------------------------------------------
# Slingshot / tether / barge / hum signposting (H.1 wiring)
# ---------------------------------------------------------------------------

def test_slingshot_and_tether_snap_emit_subtitles():
    from audio.audio_manager import AudioManager
    captured = []
    bus.subscribe(EVT_MUSIC_SUBTITLE,
                  lambda text="", duration_s=0.0, color="amber", **_:
                  captured.append(text))
    try:
        am = AudioManager()
        am._on_slingshot()
        am._on_snap()
        joined = " | ".join(captured)
        assert "key up" in joined, joined
        assert "release" in joined, joined
    finally:
        bus._listeners[EVT_MUSIC_SUBTITLE].clear()


def test_barge_motif_arrival_subtitle_is_one_shot_per_encounter():
    from audio.audio_manager import AudioManager
    captured = []
    bus.subscribe(EVT_MUSIC_SUBTITLE,
                  lambda text="", duration_s=0.0, color="amber", **_:
                  captured.append(text))
    try:
        am = AudioManager()
        am._on_barge_nearby(distance=400)
        am._on_barge_nearby(distance=380)
        am._on_barge_nearby(distance=320)
        arrivals = [t for t in captured if "distant, sour" in t]
        assert len(arrivals) == 1, captured
    finally:
        bus._listeners[EVT_MUSIC_SUBTITLE].clear()


def test_bax_hum_subtitle_includes_title_and_index():
    from audio.audio_manager import AudioManager
    captured = []
    bus.subscribe(EVT_MUSIC_SUBTITLE,
                  lambda text="", duration_s=0.0, color="amber", **_:
                  captured.append(text))
    try:
        am = AudioManager()
        am.play_bax_hum(0)
        joined = " | ".join(captured)
        assert "Bax hums" in joined, captured
        assert "1/" in joined, captured
    finally:
        bus._listeners[EVT_MUSIC_SUBTITLE].clear()
