"""
Aliveness Phase G.9 — Cargo-affects-corridor mutators.

A CorridorMutator is a behaviour overlay attached to a Corridor based on the
cargo the courier is carrying. It can modify what's drawn (warping walls,
decon strobes, misleading signage) and can fire periodic Bax lines that
ground the effect in-character.

Mutators do not own gameplay state outside themselves; they read from the
Corridor (player x, room index, elapsed time) and draw onto the same
internal surface the Corridor uses.

Public API:
    make_mutator(cargo_or_name) -> CorridorMutator | None
    CorridorMutator.update(corridor, dt)
    CorridorMutator.draw_overlay(surf, camera_x, t, palette)

Three mutators ship in this batch (per Phase G.9):
    ShroomsMutator     — walls visibly breathe and warp (epistemic shrooms)
    BiohazardMutator   — periodic decon flashes + sirens (Schrödinger VIP
                         re-themed as automated quantum-decon)
    PaperworkMutator   — misleading exit arrows + dead-end signage (sentient
                         paperwork rewrites the wayfinding)
"""

from __future__ import annotations

import math
import random

import pygame

from core.event_bus import bus, EVT_BAX_SPEAK
from core.text import get_font
from delivery.corridor.elements import (
    CORRIDOR_W, CORRIDOR_H, CEIL_Y, FLOOR_Y,
)


# ---------------------------------------------------------------------------
# Base
# ---------------------------------------------------------------------------

class CorridorMutator:
    """Abstract base. Override `update` and `draw_overlay` as needed."""

    key: str = ""           # short id ("shrooms" / "biohazard" / "paperwork")
    bax_intro_line: str = ""

    def __init__(self) -> None:
        self._t = 0.0
        self._intro_fired = False

    def attach(self, corridor) -> None:
        """Called by Corridor when the mutator is attached."""
        # Slight delay so the intro lands after the room-enter line.
        self._intro_pending_t = 4.0

    def update(self, corridor, dt: float) -> None:
        self._t += dt
        if not self._intro_fired and self.bax_intro_line:
            self._intro_pending_t -= dt
            if self._intro_pending_t <= 0:
                self._intro_fired = True
                bus.emit(EVT_BAX_SPEAK, line=self.bax_intro_line)

    def draw_overlay(self, surf: pygame.Surface, camera_x: float, t: float,
                     palette: dict) -> None:
        pass


# ---------------------------------------------------------------------------
# Shrooms — walls visibly breathe/warp
# ---------------------------------------------------------------------------

class ShroomsMutator(CorridorMutator):
    """Mycorrhizal cargo bleeds through the corridor: ceiling and floor
    edges undulate, and a faint magenta haze pulses in time with the
    breathing."""

    key = "shrooms"
    bax_intro_line = ("The shrooms are leaking through the bulkhead. "
                      "Walls are... breathing. Try not to look at 'em.")

    _AMP_CEIL  = 6
    _AMP_FLOOR = 5
    _SPEED     = 1.3

    def draw_overlay(self, surf, camera_x, t, palette):
        w = surf.get_width()
        breath = (math.sin(self._t * self._SPEED) + 1.0) * 0.5  # 0..1

        # Ceiling wobble — overlay a translucent magenta lip that rises
        # and falls with breath.
        ceil_lip = max(2, int(self._AMP_CEIL * breath))
        ov = pygame.Surface((w, ceil_lip + 2), pygame.SRCALPHA)
        ov.fill((180, 80, 200, 70))
        surf.blit(ov, (0, CEIL_Y + 1))

        # Floor wobble — symmetric strip just above the floor line.
        floor_lip = max(2, int(self._AMP_FLOOR * (1.0 - breath)))
        ov2 = pygame.Surface((w, floor_lip + 2), pygame.SRCALPHA)
        ov2.fill((140, 60, 180, 80))
        surf.blit(ov2, (0, FLOOR_Y - floor_lip - 1))

        # Per-tile breathing wave on the brick floor: a soft pulse line.
        wave_y = FLOOR_Y - 2 - int(math.sin(self._t * self._SPEED * 1.7) * 2)
        pygame.draw.line(surf, (200, 110, 220),
                         (0, wave_y), (w, wave_y), 1)

        # Faint magenta room haze (rises and falls subtly).
        haze_alpha = int(18 + 12 * breath)
        haze = pygame.Surface((w, CORRIDOR_H), pygame.SRCALPHA)
        haze.fill((180, 70, 200, haze_alpha))
        surf.blit(haze, (0, 0))


# ---------------------------------------------------------------------------
# Biohazard / Schrödinger VIP — periodic decon flashes
# ---------------------------------------------------------------------------

class BiohazardMutator(CorridorMutator):
    """Automated decon strobes wash the corridor white every 12-18 seconds,
    knocking visibility briefly while sirens cycle.

    Maps to SchrodingerVIP cargo: re-themed as automated quantum-decon for
    the passenger compartment.
    """

    key = "biohazard"
    bax_intro_line = ("Brace — automated decon cycle. Don't blame me, "
                      "blame the manifest.")

    _FLASH_DURATION = 0.4
    _CYCLE_MIN      = 12.0
    _CYCLE_MAX      = 18.0
    _WARN_PRE       = 0.6   # short amber warning before each flash

    def __init__(self) -> None:
        super().__init__()
        self._next_flash_t = random.uniform(8.0, 12.0)
        self._flash_t      = 0.0       # >0 while flash is active
        self._warn_t       = 0.0       # >0 while warning amber strobe runs

    def update(self, corridor, dt: float) -> None:
        super().update(corridor, dt)
        self._next_flash_t -= dt
        if self._flash_t > 0:
            self._flash_t = max(0.0, self._flash_t - dt)
        if self._warn_t > 0:
            self._warn_t = max(0.0, self._warn_t - dt)
        if self._next_flash_t <= self._WARN_PRE and self._warn_t <= 0 and self._flash_t <= 0:
            self._warn_t = self._WARN_PRE
        if self._next_flash_t <= 0:
            self._flash_t = self._FLASH_DURATION
            self._next_flash_t = random.uniform(self._CYCLE_MIN, self._CYCLE_MAX)
            # Bax voices the moment (cooldown-gated downstream).
            bus.emit(EVT_BAX_SPEAK, line=random.choice([
                "Brace — automated decon.",
                "Decon strobe! Eyes squinted!",
                "Wash cycle, mate. Through it!",
            ]))

    def draw_overlay(self, surf, camera_x, t, palette):
        w = surf.get_width()
        # Amber pre-flash warning lights at the ceiling rim.
        if self._warn_t > 0:
            pulse = 0.5 + 0.5 * math.sin(self._t * 14.0)
            amber_a = int(120 * pulse)
            ov = pygame.Surface((w, 6), pygame.SRCALPHA)
            ov.fill((220, 130, 10, amber_a))
            surf.blit(ov, (0, CEIL_Y + 2))

        # Decon flash — full-screen white blow-out, eased.
        if self._flash_t > 0:
            k = self._flash_t / self._FLASH_DURATION   # 1 -> 0
            alpha = int(235 * (k ** 0.6))
            ov = pygame.Surface((w, CORRIDOR_H), pygame.SRCALPHA)
            ov.fill((250, 245, 220, alpha))
            surf.blit(ov, (0, 0))
            # Stencil "DECON IN PROGRESS" in the centre.
            if k > 0.25:
                f = get_font(12, bold=True)
                msg = f.render("DECON IN PROGRESS", True, (180, 60, 40))
                surf.blit(msg, (w // 2 - msg.get_width() // 2,
                                CORRIDOR_H // 2 - msg.get_height() // 2))


# ---------------------------------------------------------------------------
# Paperwork — misleading exit signs
# ---------------------------------------------------------------------------

class PaperworkMutator(CorridorMutator):
    """Sentient paperwork rewrites the wayfinding. We draw a few small signs
    along the ceiling that point the wrong way and flicker, forcing the
    player to trust the layout instead of the signage.

    Note: this is *cosmetic* by design — game progression still goes
    rightward (the room.length contract). The lie is in the chrome.
    """

    key = "paperwork"
    bax_intro_line = ("Watch the signs. ...actually don't watch the signs. "
                      "They're lying. Bloody forms.")

    _SIGN_TEXTS = (
        "← EXIT",
        "← DROP-OFF",
        "↑ FILE BAY",
        "↓ APPEAL DESK",
        "← WAY OUT",
        "← FORM 27B",
    )
    _SPAWN_GAP_X = 480   # one sign roughly every half-room

    def __init__(self) -> None:
        super().__init__()
        # Pre-roll the sign positions deterministically so re-rendering the
        # same frame doesn't flicker their x. World-space x in pixels.
        rng = random.Random(0xFADEFADE)
        self._signs: list[tuple[float, str, float]] = []
        for x in range(220, 4800, self._SPAWN_GAP_X):
            text  = rng.choice(self._SIGN_TEXTS)
            phase = rng.uniform(0.0, 6.28)
            self._signs.append((float(x), text, phase))

    def draw_overlay(self, surf, camera_x, t, palette):
        f = get_font(9, bold=True)
        for wx, text, phase in self._signs:
            sx = int(wx - camera_x)
            if sx < -120 or sx > CORRIDOR_W + 120:
                continue
            # Flicker — drop the sign every few seconds.
            flick = math.sin(self._t * 3.0 + phase)
            if flick < -0.7:
                continue
            alpha = int(200 if flick < 0.2 else 230)
            colour = (255, 235, 130) if (self._t + phase) % 4.0 > 2.0 else (180, 80, 60)
            label = f.render(text, True, colour)
            bg = pygame.Surface((label.get_width() + 8, label.get_height() + 4),
                                pygame.SRCALPHA)
            bg.fill((30, 22, 8, 200))
            bg.blit(label, (4, 2))
            bg.set_alpha(alpha)
            surf.blit(bg, (sx - bg.get_width() // 2, CEIL_Y + 8))


# ---------------------------------------------------------------------------
# Factory
# ---------------------------------------------------------------------------

# Map cargo class names to mutator classes.
_CARGO_MUTATOR_MAP: dict[str, type[CorridorMutator]] = {
    "EpistemologicalShrooms": ShroomsMutator,
    "SchrodingerVIP":         BiohazardMutator,
    "SentientPaperwork":      PaperworkMutator,
    # AcousticArchive intentionally has no mutator — vinyl is the
    # clean baseline so the player can read other mutators against it.
}


def make_mutator(cargo) -> "CorridorMutator | None":
    """Return a mutator instance for the given cargo (object or class name)."""
    if cargo is None:
        return None
    if isinstance(cargo, str):
        name = cargo
    else:
        name = type(cargo).__name__
    cls = _CARGO_MUTATOR_MAP.get(name)
    if cls is None:
        return None
    return cls()


__all__ = [
    "CorridorMutator",
    "ShroomsMutator",
    "BiohazardMutator",
    "PaperworkMutator",
    "make_mutator",
]
