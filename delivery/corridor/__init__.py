"""
delivery.corridor — chapter-based delivery corridor system.

Public API:
    make_corridor(chapter, hardcore=False, meta=None, cargo=None,
                  time_pressure=False) -> Corridor
"""
from __future__ import annotations
from delivery.corridor.base import Corridor
from delivery.corridor.elements import Checkpoint
from delivery.corridor.mutators import make_mutator


# Aliveness G.10 — default time-pressure window per chapter (seconds).
# Long enough that careful play wins, short enough that secret-chasing is
# punished. Tunable via `make_corridor(..., time_pressure=True)`.
_PRESSURE_BUDGETS: dict[int, tuple[str, float]] = {
    1: ("ATMOSPHERE LEAK",       60.0),
    2: ("MYCELIAL BLOOM",        55.0),
    3: ("DOCK CLOSING",          50.0),
    4: ("QUANTUM COLLAPSE",      45.0),
}


def make_corridor(chapter: int, hardcore: bool = False, meta=None,
                  cargo=None, time_pressure: bool = False) -> Corridor:
    """Factory: build a Corridor for the given chapter (1-4).

    `hardcore=True` (Epic 8.4) strips the optional mid-room
    `Checkpoint` elements so the player only respawns at the start
    of each room.

    `cargo` (BaseCargo or class name) enables Aliveness G.9 — a cargo
    mutator (shrooms breathing walls, VIP decon strobes, paperwork
    misleading signs) is attached to the returned Corridor when the
    cargo matches.

    `time_pressure=True` (Aliveness G.10) enables a visible threat timer
    (gas leak / dock closing / quantum collapse). Currently triggered by
    hardcore mode automatically; can be forced on for testing.
    """
    if chapter == 1:
        from delivery.corridor.chapter1_archive import build
    elif chapter == 2:
        from delivery.corridor.chapter2_shrooms import build
    elif chapter == 3:
        from delivery.corridor.chapter3_paperwork import build
    elif chapter == 4:
        from delivery.corridor.chapter4_vip import build
    else:
        from delivery.corridor.chapter1_archive import build
    if chapter == 1:
        corridor = build(meta=meta)
    else:
        corridor = build()
    if hardcore:
        for room in corridor.rooms:
            room.elements = [el for el in room.elements
                             if not isinstance(el, Checkpoint)]
        corridor.hardcore = True
    else:
        corridor.hardcore = False

    # Aliveness G.9 — attach cargo mutator (if any).
    if cargo is not None:
        mutator = make_mutator(cargo)
        if mutator is not None:
            corridor.mutator = mutator
            if hasattr(mutator, "attach"):
                mutator.attach(corridor)

    # Aliveness G.10 — time-pressure variant. Hardcore engages it by default;
    # explicit flag lets us force it on for tests/specific seeds.
    if time_pressure or hardcore:
        kind, total = _PRESSURE_BUDGETS.get(chapter, ("PRESSURE", 50.0))
        corridor.pressure_kind  = kind
        corridor.pressure_total = float(total)
        corridor.pressure_t     = float(total)

    return corridor


__all__ = ["make_corridor", "Corridor"]
