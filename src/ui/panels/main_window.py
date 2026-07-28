"""
main_window.py — Fenêtre principale : Outil de Préparation de Dataset.

Architecture :
  ┌──────────────────────────────────────────────────────┐
  │  Barre d'outils  (logo + boutons avec icônes réelles)│
  ├──────────────────────────────────────────────────────┤
  │  Zone de travail  (panneau actif)                    │
  ├──────────────────────────────────────────────────────┤
  │  Barre d'état                                        │
  └──────────────────────────────────────────────────────┘
"""
from __future__ import annotations
import tkinter as tk

from .. import theme as t
from ..widgets import HRule, VRule
from ..icons import Icons
from .image_conversion_panel import ImageConversionPanel
from .dataset_split_panel    import DatasetSplitPanel
from .rename_panel           import RenamePanel
from .organize_panel         import OrganizePanel
from .validate_panel         import ValidatePanel


from src.i18n import tr

# ── Définition des outils ─────────────────────────────────────────────────────
_TOOLS = [
    (tr("tool_conversion"), "image_conversion", "tool_image",    "tool_image_off"),
    (tr("tool_split"),      "dataset_split",    "tool_split",    "tool_split_off"),
    (tr("tool_rename"),     "rename_files",     "tool_rename",   "tool_rename_off"),
    (tr("tool_organize"),   "organize_dataset", "tool_organize", "tool_organize_off"),
    (tr("tool_validate"),   "validate_dataset", "tool_validate", "tool_validate_off"),
]


class _ToolButton(tk.Frame):
    """Bouton de barre d'outils avec icône réelle + état actif / inactif."""

    def __init__(self, parent, label: str, tool_id: str,
                 icon_on, icon_off, on_click, **kw):
        super().__init__(parent, bg=t.TOOLBAR_BG, cursor="hand2", **kw)
        self._tool_id  = tool_id
        self._on_click = on_click
        self._active   = False
        self._icon_on  = icon_on
        self._icon_off = icon_off

        # Icône + texte
        self._lbl = tk.Label(self, text=f"  {label}",
                             image=icon_off, compound=tk.LEFT,
                             bg=t.TOOLBAR_BG, fg=t.TEXT_MUTED,
                             font=t.F_SM, padx=12, pady=10,
                             cursor="hand2")
        self._lbl.pack()

        # Indicateur bleu en bas
        self._bar = tk.Frame(self, bg=t.TOOLBAR_BG, height=3)
        self._bar.pack(fill="x")

        for w in (self, self._lbl):
            w.bind("<Enter>",           self._on_enter)
            w.bind("<Leave>",           self._on_leave)
            w.bind("<ButtonRelease-1>", lambda _: self._on_click(self._tool_id))

    def set_active(self, active: bool):
        self._active = active
        bg  = t.ACCENT_LT   if active else t.TOOLBAR_BG
        fg  = t.ACCENT      if active else t.TEXT_MUTED
        bar = t.ACCENT      if active else t.TOOLBAR_BG
        ico = self._icon_on if active else self._icon_off

        self.config(bg=bg)
        self._lbl.config(bg=bg, fg=fg, image=ico)
        self._bar.config(bg=bar)

    def update_theme(self):
        bg  = t.ACCENT_LT   if self._active else t.TOOLBAR_BG
        fg  = t.ACCENT      if self._active else t.TEXT_MUTED
        bar = t.ACCENT      if self._active else t.TOOLBAR_BG
        self.config(bg=bg)
        self._lbl.config(bg=bg, fg=fg)
        self._bar.config(bg=bar)

    def _on_enter(self, _):
        if not self._active:
            self.config(bg=t.SURFACE2)
            self._lbl.config(bg=t.SURFACE2)

    def _on_leave(self, _):
        if not self._active:
            self.config(bg=t.TOOLBAR_BG)
            self._lbl.config(bg=t.TOOLBAR_BG)


try:
    from tkinterdnd2 import TkinterDnD
    BaseTk = TkinterDnD.Tk
except ImportError:
    BaseTk = tk.Tk


class MainWindow(BaseTk):
    """Fenêtre principale — Outil de Préparation de Dataset."""

    WIN_W, WIN_H = 1000, 700

    def __init__(self):
        super().__init__()
        self.title("Outil de Préparation de Dataset")
        self.configure(bg=t.BG)
        self.minsize(self.WIN_W, self.WIN_H)
        self.geometry(f"{self.WIN_W}x{self.WIN_H}")
        self._center()

        t.apply_styles(self)
        self._icons = Icons()

        self._tool_buttons: dict[str, _ToolButton] = {}
        self._panels:       dict[str, tk.Frame]    = {}
        self._active_tool  = ""

        self._build()
        self._switch_tool("image_conversion")

    # ── Centrage ──────────────────────────────────────────────────────────────
    def _center(self):
        self.update_idletasks()
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        x = (sw - self.WIN_W) // 2
        y = (sh - self.WIN_H) // 2
        self.geometry(f"{self.WIN_W}x{self.WIN_H}+{x}+{y}")

    # ── Construction ──────────────────────────────────────────────────────────
    def _build(self):
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self._build_toolbar()    # row 0
        self._build_workspace()  # row 1
        self._build_statusbar()  # row 2

    # ── Barre d'outils ────────────────────────────────────────────────────────
    def _build_toolbar(self):
        self._toolbar = tk.Frame(self, bg=t.TOOLBAR_BG)
        self._toolbar.grid(row=0, column=0, sticky="ew")

        # Logo
        self._logo_frame = tk.Frame(self._toolbar, bg=t.TOOLBAR_BG)
        self._logo_frame.pack(side="left", padx=(16, 24))

        logo_box = tk.Frame(self._logo_frame, bg=t.ACCENT, width=30, height=30)
        logo_box.pack(side="left", padx=(0, 8), pady=10)
        logo_box.pack_propagate(False)
        tk.Label(logo_box, text="D", bg=t.ACCENT, fg=t.SURFACE,
                 font=(t.FONT, 12, "bold")).place(relx=0.5, rely=0.5, anchor="center")

        txt_frame = tk.Frame(self._logo_frame, bg=t.TOOLBAR_BG)
        txt_frame.pack(side="left")
        self._logo_txt1 = tk.Label(txt_frame, text="Dataset Prep", bg=t.TOOLBAR_BG, fg=t.TEXT,
                                   font=(t.FONT, 10, "bold"))
        self._logo_txt1.pack(anchor="w")
        self._logo_txt2 = tk.Label(txt_frame, text="Outil de préparation", bg=t.TOOLBAR_BG,
                                   fg=t.TEXT_MUTED, font=(t.FONT, 8))
        self._logo_txt2.pack(anchor="w")

        VRule(self._toolbar).pack(side="left", fill="y", pady=8, padx=(0, 4))

        # Boutons outils avec vraies icônes
        for label, tool_id, ico_on, ico_off in _TOOLS:
            btn = _ToolButton(
                self._toolbar,
                label=label,
                tool_id=tool_id,
                icon_on=getattr(self._icons, ico_on),
                icon_off=getattr(self._icons, ico_off),
                on_click=self._switch_tool,
            )
            btn.pack(side="left")
            self._tool_buttons[tool_id] = btn

        HRule(self).grid(row=0, column=0, sticky="sew")

    # ── Zone de travail ───────────────────────────────────────────────────────
    def _build_workspace(self):
        self._workspace = tk.Frame(self, bg=t.BG)
        self._workspace.grid(row=1, column=0, sticky="nsew")
        self._workspace.grid_rowconfigure(0, weight=1)
        self._workspace.grid_columnconfigure(0, weight=1)

        icons = self._icons
        self._panels["image_conversion"] = ImageConversionPanel(
            self._workspace, icons=icons, on_status=self._set_status)
        self._panels["dataset_split"]    = DatasetSplitPanel(
            self._workspace, icons=icons, on_status=self._set_status)
        self._panels["rename_files"]     = RenamePanel(
            self._workspace, icons=icons, on_status=self._set_status)
        self._panels["organize_dataset"] = OrganizePanel(
            self._workspace, icons=icons, on_status=self._set_status)
        self._panels["validate_dataset"] = ValidatePanel(
            self._workspace, icons=icons, on_status=self._set_status)

        for panel in self._panels.values():
            panel.grid(row=0, column=0, sticky="nsew")

    # ── Barre d'état ──────────────────────────────────────────────────────────
    def _build_statusbar(self):
        HRule(self).grid(row=1, column=0, sticky="sew")

        self._statusbar = tk.Frame(self, bg=t.SURFACE)
        self._statusbar.grid(row=2, column=0, sticky="ew")

        # Pastille d'état (verte = prêt, orange = en cours)
        self._dot = tk.Frame(self._statusbar, bg=t.SUCCESS, width=8, height=8)
        self._dot.pack(side="left", padx=(14, 6), pady=9)
        self._dot.pack_propagate(False)

        self._status_var = tk.StringVar(value="Prêt")
        tk.Label(self._statusbar, textvariable=self._status_var,
                 bg=t.SURFACE, fg=t.TEXT_SUB, font=t.F_SM).pack(side="left")

        VRule(self._statusbar).pack(side="left", fill="y", pady=5, padx=14)

        tk.Label(self._statusbar, text="v1.0  ·  Outil de Préparation de Dataset",
                 bg=t.SURFACE, fg=t.TEXT_MUTED, font=t.F_SM).pack(side="left")

        VRule(self._statusbar).pack(side="left", fill="y", pady=5, padx=14)

        self._op_var = tk.StringVar(value="Opération : Aucune")
        tk.Label(self._statusbar, textvariable=self._op_var,
                 bg=t.SURFACE, fg=t.TEXT_MUTED, font=t.F_SM).pack(side="left")

    # ── Navigation ────────────────────────────────────────────────────────────
    def _switch_tool(self, tool_id: str):
        if tool_id == self._active_tool:
            return

        if self._active_tool in self._tool_buttons:
            self._tool_buttons[self._active_tool].set_active(False)

        self._active_tool = tool_id

        if tool_id in self._tool_buttons:
            self._tool_buttons[tool_id].set_active(True)

        if tool_id in self._panels:
            self._panels[tool_id].tkraise()

        tool_name = next((lbl for lbl, tid, *_ in _TOOLS if tid == tool_id), tool_id)
        self._op_var.set(f"Outil actif : {tool_name}")
        self._status_var.set("Prêt")
        self._dot.config(bg=t.SUCCESS)

    # ── Mise à jour de la barre d'état (appelé depuis les panneaux) ───────────
    def _set_status(self, message: str):
        """Met à jour la barre d'état depuis n'importe quel thread (via after)."""
        is_busy = any(
            kw in message.lower()
            for kw in ("cours", "analyse", "conversion", "renommage",
                       "séparation", "organisation", "validation")
        )
        self.after(0, self._status_var.set, message)
        self.after(0, self._op_var.set, f"Opération : {message}")
        self.after(0, self._dot.config, {"bg": t.WARNING if is_busy else t.SUCCESS})
