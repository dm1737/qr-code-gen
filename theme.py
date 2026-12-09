"""Design tokens and font helpers for the RAISE Consulting styled GUI.

All colors mirror the RAISE Consulting flat dark web theme. Font helpers probe
the system font list once and fall back to Segoe UI when the brand fonts
(Inter, Space Grotesk) are not installed.
"""

from __future__ import annotations

import tkinter.font as tkfont

# ------------------------------------------------------------------ colors
BACKGROUND = "#0A0F14"
CARD = "#0A0F14"
FOREGROUND = "#F5F5F5"
PRIMARY = "#00D5FF"
PRIMARY_HOVER = "#00B8DB"
SECONDARY = "#0055FF"
SECONDARY_HOVER = "#0044CC"
ACCENT = "#FF2B00"
MUTED = "#0F363E"
MUTED_FOREGROUND = "#5982AB"
BORDER = "#334252"

# ------------------------------------------------------------------- fonts
HEADING_FAMILY = "Space Grotesk"
BODY_FAMILY = "Inter"
FALLBACK_FAMILY = "Segoe UI"

_families: set[str] | None = None


def _available_families() -> set[str]:
    """Return the set of installed font family names (probed once)."""
    global _families
    if _families is None:
        try:
            _families = {name.lower() for name in tkfont.families()}
        except Exception:  # noqa: BLE001 - no Tk root yet; fall back below
            _families = set()
    return _families


def _resolve(family: str) -> str:
    return family if family.lower() in _available_families() else FALLBACK_FAMILY


def heading_font(size: int, weight: str = "bold") -> tuple[str, int, str]:
    """Font spec for headings (Space Grotesk, falling back to Segoe UI)."""
    return (_resolve(HEADING_FAMILY), size, weight)


def body_font(size: int) -> tuple[str, int]:
    """Font spec for body text and labels (Inter, falling back to Segoe UI)."""
    return (_resolve(BODY_FAMILY), size)
