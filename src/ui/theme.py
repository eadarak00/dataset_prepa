"""
theme.py — Palettes dynamiques (Sombre / Clair), détection automatique de l'OS et styles ttk.
Dataset Preparation Tool.
"""
from __future__ import annotations
import os
import subprocess
import tkinter as tk
from tkinter import ttk

DARK_PALETTE = {
    "BG":          "#0F172A",
    "SURFACE":     "#1E293B",
    "SURFACE2":    "#334155",
    "SURFACE3":    "#475569",
    "BORDER":      "#334155",
    "ACCENT":      "#3B82F6",
    "ACCENT_DK":   "#2563EB",
    "ACCENT_LT":   "#1E3A8A",
    "SUCCESS":     "#22C55E",
    "WARNING":     "#F59E0B",
    "DANGER":      "#EF4444",
    "TEXT":        "#F8FAFC",
    "TEXT_SUB":    "#E2E8F0",
    "TEXT_MUTED":  "#94A3B8",
    "TOOLBAR_BG":  "#1E293B",
}

LIGHT_PALETTE = {
    "BG":          "#F8FAFC",
    "SURFACE":     "#FFFFFF",
    "SURFACE2":    "#F1F5F9",
    "SURFACE3":    "#E2E8F0",
    "BORDER":      "#E2E8F0",
    "ACCENT":      "#2563EB",
    "ACCENT_DK":   "#1D4ED8",
    "ACCENT_LT":   "#EFF6FF",
    "SUCCESS":     "#16A34A",
    "WARNING":     "#D97706",
    "DANGER":      "#DC2626",
    "TEXT":        "#0F172A",
    "TEXT_SUB":    "#334155",
    "TEXT_MUTED":  "#64748B",
    "TOOLBAR_BG":  "#FFFFFF",
}


def detect_system_theme() -> str:
    """Détecte si l'ordinateur est configuré en mode Sombre ('dark') ou Clair ('light')."""
    try:
        res = subprocess.run(["gsettings", "get", "org.gnome.desktop.interface", "color-scheme"],
                             capture_output=True, text=True, timeout=1)
        out = res.stdout.strip().lower()
        if "dark" in out:
            return "dark"

        res2 = subprocess.run(["gsettings", "get", "org.gnome.desktop.interface", "gtk-theme"],
                              capture_output=True, text=True, timeout=1)
        out2 = res2.stdout.strip().lower()
        if "dark" in out2:
            return "dark"
    except Exception:
        pass

    for env in ("COLOR_SCHEME", "GTK_THEME"):
        val = os.environ.get(env, "").lower()
        if "dark" in val:
            return "dark"

    return "dark"


# Mode Clair professionnel permanent
_MODE = "light"
_PALETTE = LIGHT_PALETTE

# Variables de thèmes exposées
BG          = _PALETTE["BG"]
SURFACE     = _PALETTE["SURFACE"]
SURFACE2    = _PALETTE["SURFACE2"]
SURFACE3    = _PALETTE["SURFACE3"]
BORDER      = _PALETTE["BORDER"]
ACCENT      = _PALETTE["ACCENT"]
ACCENT_DK   = _PALETTE["ACCENT_DK"]
ACCENT_LT   = _PALETTE["ACCENT_LT"]
SUCCESS     = _PALETTE["SUCCESS"]
WARNING     = _PALETTE["WARNING"]
DANGER      = _PALETTE["DANGER"]
TEXT        = _PALETTE["TEXT"]
TEXT_SUB    = _PALETTE["TEXT_SUB"]
TEXT_MUTED  = _PALETTE["TEXT_MUTED"]
TOOLBAR_BG  = _PALETTE["TOOLBAR_BG"]

# Typographie
FONT      = "Inter"
F_XS      = (FONT, 8)
F_SM      = (FONT, 9)
F_BASE    = (FONT, 10)
F_BASE_B  = (FONT, 10, "bold")
F_MD      = (FONT, 11)
F_MD_B    = (FONT, 11, "bold")
F_LG      = (FONT, 13, "bold")
F_TITLE   = (FONT, 16, "bold")
F_LOGO    = (FONT, 12, "bold")


def set_theme_mode(mode: str):
    """Bascule entre le mode 'dark' et le mode 'light'."""
    global _MODE, _PALETTE, BG, SURFACE, SURFACE2, SURFACE3, BORDER
    global ACCENT, ACCENT_DK, ACCENT_LT, SUCCESS, WARNING, DANGER
    global TEXT, TEXT_SUB, TEXT_MUTED, TOOLBAR_BG

    _MODE = mode if mode in ("dark", "light") else "dark"
    _PALETTE = DARK_PALETTE if _MODE == "dark" else LIGHT_PALETTE

    BG          = _PALETTE["BG"]
    SURFACE     = _PALETTE["SURFACE"]
    SURFACE2    = _PALETTE["SURFACE2"]
    SURFACE3    = _PALETTE["SURFACE3"]
    BORDER      = _PALETTE["BORDER"]
    ACCENT      = _PALETTE["ACCENT"]
    ACCENT_DK   = _PALETTE["ACCENT_DK"]
    ACCENT_LT   = _PALETTE["ACCENT_LT"]
    SUCCESS     = _PALETTE["SUCCESS"]
    WARNING     = _PALETTE["WARNING"]
    DANGER      = _PALETTE["DANGER"]
    TEXT        = _PALETTE["TEXT"]
    TEXT_SUB    = _PALETTE["TEXT_SUB"]
    TEXT_MUTED  = _PALETTE["TEXT_MUTED"]
    TOOLBAR_BG  = _PALETTE["TOOLBAR_BG"]


def apply_styles(root: tk.Tk) -> None:
    """Applique les styles ttk globaux."""
    s = ttk.Style(root)
    s.theme_use("clam")

    s.configure("App.Horizontal.TProgressbar",
                troughcolor=SURFACE2, background=ACCENT,
                bordercolor=SURFACE2, lightcolor=ACCENT,
                darkcolor=ACCENT, thickness=8, relief="flat")

    s.configure("App.Vertical.TScrollbar",
                background=SURFACE3, troughcolor=SURFACE2,
                bordercolor=SURFACE2, arrowcolor=TEXT_MUTED,
                gripcount=0, relief="flat", width=8)
    s.map("App.Vertical.TScrollbar",
          background=[("active", BORDER), ("!active", SURFACE3)])

    s.configure("App.TCombobox",
                fieldbackground=SURFACE2, background=SURFACE2,
                foreground=TEXT, selectbackground=ACCENT_LT,
                selectforeground=TEXT, bordercolor=BORDER,
                lightcolor=BORDER, darkcolor=BORDER,
                arrowcolor=TEXT_MUTED, relief="flat", padding=(8, 5))
    s.map("App.TCombobox",
          fieldbackground=[("readonly", SURFACE2)],
          background=[("readonly", SURFACE2)])

    s.configure("App.TSeparator", background=BORDER)
