"""Music subtitle channel (Plan §7.5).

A first-class signposting layer for diegetic and adaptive music cues.
Distinct from Bax's cockpit speech:

  - Bax speech:     typewriter, white-amber, mixed case, cockpit strip.
  - Music subtitle: instant-display, bracketed, italic, dim amber-grey,
                    lower-third (above the cargo HUD, below the action).

Subscribes to ``EVT_MUSIC_SUBTITLE`` and shows one line at a time. New
lines replace the active line (no stacking — Plan §8.8 risk register).

Color keys map to the amber/grey/red palette already in use elsewhere
in the game.
"""
from __future__ import annotations

from collections import deque

import pygame

from core.event_bus import EVT_MUSIC_SUBTITLE, Subscriber


_PALETTE: dict[str, tuple[int, int, int]] = {
    "amber": (210, 175, 105),
    "grey":  (170, 170, 175),
    "red":   (210, 110, 100),
    "blue":  (140, 175, 210),
}


class MusicSubtitleRenderer(Subscriber):
    """Bottom-third overlay listening on the music subtitle bus."""

    def __init__(self, screen_w: int, screen_h: int) -> None:
        super().__init__()
        self._screen_w = int(screen_w)
        self._screen_h = int(screen_h)
        # One slot — newest cue wins. A short queue (max 2) prevents two
        # rapid cues from stomping each other entirely; the renderer
        # rotates to the queued cue when the active one's time expires.
        self._queue: deque[tuple[str, float, str]] = deque(maxlen=2)
        self._active_text:  str   = ""
        self._active_color: str   = "amber"
        self._t_left:       float = 0.0
        self._alpha:        float = 0.0
        self._enabled: bool = True
        self._min_gap_s: float = 0.0  # rate-limit during peak action
        self._rate_t: float = 0.0
        self.subscribe(EVT_MUSIC_SUBTITLE, self._on_subtitle)

    # ------------------------------------------------------------------
    @property
    def enabled(self) -> bool:
        return self._enabled

    def set_enabled(self, on: bool) -> None:
        self._enabled = bool(on)
        if not self._enabled:
            self._active_text = ""
            self._t_left = 0.0
            self._alpha = 0.0
            self._queue.clear()

    @property
    def active_text(self) -> str:
        return self._active_text

    @property
    def active_color(self) -> str:
        return self._active_color

    # ------------------------------------------------------------------
    def _on_subtitle(self, text: str = "", duration_s: float = 3.5,
                     color: str = "amber", **_) -> None:
        if not self._enabled:
            return
        text = (text or "").strip()
        if not text:
            return
        # Rate-limit per Plan §8.8: at most one new line per 1.5 s under
        # peak action. The active line is preserved; new ones queue.
        if self._rate_t > 0.0:
            self._queue.append((text, float(duration_s), color))
            return
        self._show(text, duration_s, color)

    def _show(self, text: str, duration_s: float, color: str) -> None:
        self._active_text = text
        self._active_color = color if color in _PALETTE else "amber"
        self._t_left = max(0.4, float(duration_s))
        # 80 ms fade-in
        self._alpha = 0.0
        self._rate_t = 1.5

    # ------------------------------------------------------------------
    def update(self, dt: float) -> None:
        if self._rate_t > 0.0:
            self._rate_t = max(0.0, self._rate_t - dt)
        if self._t_left > 0.0:
            self._t_left = max(0.0, self._t_left - dt)
            if self._alpha < 1.0:
                self._alpha = min(1.0, self._alpha + dt / 0.080)
            if self._t_left == 0.0:
                self._active_text = ""
        # Fade-out is owed to the next line transition; once we hit 0,
        # if the queue has a line waiting we pull it up.
        if self._active_text == "" and self._queue:
            txt, dur, col = self._queue.popleft()
            self._show(txt, dur, col)

    def draw(self, surface: pygame.Surface) -> None:
        if not self._enabled or not self._active_text:
            return
        try:
            font = pygame.font.SysFont("consolas,courier,monospace", 18, italic=True)
        except Exception:
            font = pygame.font.Font(None, 20)
        rgb = _PALETTE.get(self._active_color, _PALETTE["amber"])
        alpha = int(min(255, max(0, self._alpha * 230)))
        line = f"[{self._active_text}]"
        # Drop-shadow for readability over the cockpit and asteroid fields
        shadow = font.render(line, True, (0, 0, 0))
        body   = font.render(line, True, rgb)
        try:
            shadow.set_alpha(min(180, alpha))
            body.set_alpha(alpha)
        except Exception:
            pass
        sw, sh = surface.get_size()
        x = (sw - body.get_width()) // 2
        # Lower-third — sit just above the cargo widget zone.
        y = int(sh * 0.78)
        surface.blit(shadow, (x + 1, y + 1))
        surface.blit(body,   (x, y))

    def teardown(self) -> None:
        self.unsubscribe_all()
