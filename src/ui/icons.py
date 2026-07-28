"""
icons.py — Icônes vectorielles dessinées avec Pillow / ImageDraw.
Pas d'emojis — formes géométriques propres rendues sur fond transparent.
Instancier Icons() après la création de la fenêtre Tk.
"""
from __future__ import annotations
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont, ImageTk


# ── Helpers ───────────────────────────────────────────────────────────────────

def _canvas(n: int, bg=(0, 0, 0, 0)) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGBA", (n, n), bg)
    return img, ImageDraw.Draw(img)


def _photo(img: Image.Image) -> ImageTk.PhotoImage:
    buf = BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return ImageTk.PhotoImage(data=buf.read())


def _resize(img: Image.Image, size: int) -> Image.Image:
    return img.resize((size, size), Image.LANCZOS)


# ── Palette (RGBA) ─────────────────────────────────────────────────────────────
_BLUE   = (37, 99, 235, 255)    # ACCENT
_WHITE  = (255, 255, 255, 255)
_GRAY   = (107, 114, 128, 255)  # TEXT_MUTED
_GREEN  = (22, 163, 74, 255)
_ORANGE = (217, 119, 6, 255)
_RED    = (220, 38, 38, 255)


# ═══════════════════════════════════════════════════════════════════════════════
#  ICÔNES BARRE D'OUTILS  (22×22)
# ═══════════════════════════════════════════════════════════════════════════════

def make_icon_image(size: int = 22, color=_BLUE) -> ImageTk.PhotoImage:
    """Icône image : cadre photo avec montagne + soleil."""
    img, d = _canvas(size)
    s = size
    m = 2

    # Cadre extérieur
    d.rectangle([m, m, s - m - 1, s - m - 1], outline=color, width=2)

    # Montagne (triangle)
    cy = s - m - 4
    mid = s // 2
    d.polygon([m + 3, cy, mid, m + 5, s - m - 4, cy], fill=color)

    # Soleil (petit cercle)
    r = s // 8
    sx, sy = s - m - 6, m + 4
    d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=color)

    return _photo(img)


def make_icon_split(size: int = 22, color=_BLUE) -> ImageTk.PhotoImage:
    """Icône séparation : un trait qui se divise en deux."""
    img, d = _canvas(size)
    s = size
    cx = s // 2

    # Tige principale (gauche → centre)
    d.line([2, s // 2, cx - 1, s // 2], fill=color, width=2)

    # Branche haute
    d.line([cx, s // 2, cx, 4], fill=color, width=2)
    d.line([cx, 4, s - 3, 4], fill=color, width=2)
    # Flèche haute
    d.polygon([s - 3, 2, s - 3, 6, s - 1, 4], fill=color)

    # Branche basse
    d.line([cx, s // 2, cx, s - 4], fill=color, width=2)
    d.line([cx, s - 4, s - 3, s - 4], fill=color, width=2)
    # Flèche basse
    d.polygon([s - 3, s - 6, s - 3, s - 2, s - 1, s - 4], fill=color)

    # Branche milieu
    d.line([cx, s // 2, s - 3, s // 2], fill=color, width=2)
    d.polygon([s - 3, s // 2 - 2, s - 3, s // 2 + 2, s - 1, s // 2], fill=color)

    return _photo(img)


def make_icon_rename(size: int = 22, color=_BLUE) -> ImageTk.PhotoImage:
    """Icône renommage : crayon incliné."""
    img, d = _canvas(size)
    s = size

    # Corps du crayon (parallélogramme incliné)
    body = [(4, s - 6), (s - 6, 4), (s - 3, 7), (7, s - 3)]
    d.polygon(body, fill=color)

    # Pointe (triangle)
    tip = [(7, s - 3), (s - 3, 7), (s - 1, s - 1)]
    d.polygon(tip, fill=(*color[:3], 160))

    # Gomme (rectangle en haut à droite)
    d.rectangle([s - 7, 2, s - 2, 5], fill=_WHITE)
    d.rectangle([s - 7, 2, s - 2, 5], outline=color, width=1)

    return _photo(img)


def make_icon_organize(size: int = 22, color=_BLUE) -> ImageTk.PhotoImage:
    """Icône organisation : dossiers empilés avec onglet."""
    img, d = _canvas(size)
    s = size

    # Dossier du bas
    d.rectangle([2, 8, s - 2, s - 2], outline=color, width=2)

    # Onglet du dossier du bas
    d.rectangle([2, 6, s // 2, 8], fill=color)

    # Petits traits (fichiers à l'intérieur)
    for i, y in enumerate([11, 14, 17]):
        d.line([5, y, s - 5, y], fill=color, width=1)

    # Dossier du haut (coin supérieur gauche) — plus petit
    d.rectangle([2, 2, s // 2 - 1, 7], outline=color, width=1)

    return _photo(img)


def make_icon_validate(size: int = 22, color=_BLUE) -> ImageTk.PhotoImage:
    """Icône validation : bouclier avec coche."""
    img, d = _canvas(size)
    s = size

    # Bouclier
    shield = [
        (s // 2, 2),
        (s - 3, 5),
        (s - 3, s // 2 + 2),
        (s // 2, s - 2),
        (3, s // 2 + 2),
        (3, 5),
    ]
    d.polygon(shield, outline=color, width=2)

    # Coche à l'intérieur
    d.line([6, s // 2, s // 2 - 1, s - 7, s - 5, 8],
           fill=color, width=2)

    return _photo(img)


# ═══════════════════════════════════════════════════════════════════════════════
#  ICÔNES BOUTONS D'ACTION  (16×16)
# ═══════════════════════════════════════════════════════════════════════════════

def make_icon_convert_action(size: int = 16) -> ImageTk.PhotoImage:
    """Flèche de rotation (conversion)."""
    img, d = _canvas(size)
    s = size
    c = _WHITE

    # Arc (simulated with line segments)
    cx, cy, r = s // 2, s // 2, s // 2 - 3
    import math
    pts = []
    for deg in range(30, 330, 15):
        rad = math.radians(deg)
        pts.append((cx + r * math.cos(rad), cy - r * math.sin(rad)))
    for i in range(len(pts) - 1):
        d.line([pts[i], pts[i + 1]], fill=c, width=2)

    # Flèche
    d.polygon([s - 3, 4, s - 3, 9, s - 7, 6], fill=c)

    return _photo(img)


def make_icon_split_action(size: int = 16) -> ImageTk.PhotoImage:
    """Icône séparation petite — même motif que la barre d'outils."""
    return make_icon_split(size, color=_WHITE)


def make_icon_rename_action(size: int = 16) -> ImageTk.PhotoImage:
    return make_icon_rename(size, color=_WHITE)


def make_icon_organize_action(size: int = 16) -> ImageTk.PhotoImage:
    return make_icon_organize(size, color=_WHITE)


def make_icon_validate_action(size: int = 16) -> ImageTk.PhotoImage:
    return make_icon_validate(size, color=_WHITE)


# ── Icônes communes ────────────────────────────────────────────────────────────

def make_icon_folder(size: int = 16) -> ImageTk.PhotoImage:
    """Dossier ouvert."""
    img, d = _canvas(size)
    s = size
    c = _BLUE

    # Corps
    d.rectangle([1, 5, s - 2, s - 2], outline=c, width=2)
    # Onglet
    d.rectangle([1, 3, s // 2, 5], fill=c)

    return _photo(img)


def make_icon_check(size: int = 14) -> ImageTk.PhotoImage:
    """Coche verte."""
    img, d = _canvas(size)
    s = size
    d.line([2, s // 2, s // 2 - 1, s - 3, s - 2, 2],
           fill=_GREEN, width=2)
    return _photo(img)


def make_icon_cross(size: int = 14) -> ImageTk.PhotoImage:
    """Croix rouge."""
    img, d = _canvas(size)
    m = 2
    s = size
    d.line([m, m, s - m, s - m], fill=_RED, width=2)
    d.line([s - m, m, m, s - m], fill=_RED, width=2)
    return _photo(img)


# ═══════════════════════════════════════════════════════════════════════════════
#  Conteneur principal
# ═══════════════════════════════════════════════════════════════════════════════

class Icons:
    """Toutes les icônes de l'application. À créer après Tk()."""

    def __init__(self):
        # ── Barre d'outils (22px, bleu) ──────────────────────────────────────
        self.tool_image    = make_icon_image(22, _BLUE)
        self.tool_split    = make_icon_split(22, _BLUE)
        self.tool_rename   = make_icon_rename(22, _BLUE)
        self.tool_organize = make_icon_organize(22, _BLUE)
        self.tool_validate = make_icon_validate(22, _BLUE)

        # ── Barre d'outils (22px, gris — état inactif) ───────────────────────
        self.tool_image_off    = make_icon_image(22, _GRAY)
        self.tool_split_off    = make_icon_split(22, _GRAY)
        self.tool_rename_off   = make_icon_rename(22, _GRAY)
        self.tool_organize_off = make_icon_organize(22, _GRAY)
        self.tool_validate_off = make_icon_validate(22, _GRAY)

        # ── Boutons d'action (16px, blanc) ────────────────────────────────────
        self.act_convert  = make_icon_convert_action(16)
        self.act_split    = make_icon_split_action(16)
        self.act_rename   = make_icon_rename_action(16)
        self.act_organize = make_icon_organize_action(16)
        self.act_validate = make_icon_validate_action(16)

        # ── Communs ────────────────────────────────────────────────────────────
        self.folder = make_icon_folder(16)
        self.check  = make_icon_check(14)
        self.cross  = make_icon_cross(14)
