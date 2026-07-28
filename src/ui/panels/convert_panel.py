"""
convert_panel.py — Panneau droit : destination, résumé, progression, conversion.
"""
from __future__ import annotations
import tkinter as tk
from tkinter import ttk, filedialog
from typing import Callable

from .. import theme as t
from ..widgets import Card, FlatButton, HRule, SectionHeader


class ConvertPanel(tk.Frame):
    """
    Panneau droit :
    - Sélection du répertoire de sortie
    - Résumé de la sélection
    - Barre de progression
    - Bouton Convertir
    """

    def __init__(self, parent, icons, on_convert: Callable[[], None], **kw):
        super().__init__(parent, bg=t.BG, **kw)
        self._icons      = icons
        self._on_convert = on_convert
        self._dst_var    = tk.StringVar()
        self._build()

    # ── Construction ──────────────────────────────────────────────────────────
    def _build(self):
        self.grid_rowconfigure(0, weight=0)
        self.grid_rowconfigure(1, weight=0)
        self.grid_rowconfigure(2, weight=0)
        self.grid_rowconfigure(3, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self._build_dest_card()
        self._build_summary_card()
        self._build_progress_card()
        self._build_action()

    # ── Carte destination ─────────────────────────────────────────────────────
    def _build_dest_card(self):
        card = Card(self, title="Répertoire de sortie")
        card.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        body = card.body

        row = tk.Frame(body, bg=t.SURFACE)
        row.pack(fill="x")

        entry = tk.Entry(row, textvariable=self._dst_var,
                         bg=t.SURFACE2, fg=t.TEXT, insertbackground=t.TEXT,
                         relief="flat", font=t.F_BASE, bd=0,
                         highlightthickness=1, highlightcolor=t.ACCENT,
                         highlightbackground=t.BORDER)
        entry.pack(side="left", fill="x", expand=True, ipady=6, padx=(0, 8))

        FlatButton(row, image=self._icons.folder_browse, text="  Parcourir",
                   compound=tk.LEFT, command=self._browse,
                   bg=t.SURFACE3, fg=t.TEXT_SUB, padx=10, pady=5
                   ).pack(side="right")

    # ── Carte résumé ──────────────────────────────────────────────────────────
    def _build_summary_card(self):
        card = Card(self, title="Résumé")
        card.grid(row=1, column=0, sticky="ew", pady=(0, 8))
        self._summary_body = card.body
        self._render_summary(0, 0)

    def _render_summary(self, total: int, selected: int):
        for w in self._summary_body.winfo_children():
            if isinstance(w, SectionHeader):
                continue
            w.destroy()

        def row(label, value, color=t.TEXT):
            f = tk.Frame(self._summary_body, bg=t.SURFACE)
            f.pack(fill="x", pady=3)
            tk.Label(f, text=label, bg=t.SURFACE, fg=t.TEXT_MUTED,
                     font=t.F_BASE).pack(side="left")
            tk.Label(f, text=value, bg=t.SURFACE, fg=color,
                     font=t.F_BASE_B).pack(side="right")

        row("BMP détectés :", str(total))
        row("Sélectionnés :", str(selected),
            t.ACCENT if selected > 0 else t.TEXT_MUTED)
        row("Format de sortie :", "PNG (sans perte)", t.SUCCESS)

    # ── Carte progression ─────────────────────────────────────────────────────
    def _build_progress_card(self):
        card = Card(self, title="Progression")
        card.grid(row=2, column=0, sticky="ew", pady=(0, 8))
        body = card.body

        self._progress = ttk.Progressbar(body, orient="horizontal",
                                          mode="determinate",
                                          style="App.Horizontal.TProgressbar")
        self._progress.pack(fill="x", pady=(0, 8))

        self._prog_lbl = tk.StringVar(value="—")
        tk.Label(body, textvariable=self._prog_lbl,
                 bg=t.SURFACE, fg=t.TEXT_MUTED, font=t.F_SM).pack(anchor="w")

    # ── Zone action ───────────────────────────────────────────────────────────
    def _build_action(self):
        frame = tk.Frame(self, bg=t.BG)
        frame.grid(row=3, column=0, sticky="sew", pady=8)

        HRule(frame).pack(fill="x", pady=(0, 12))

        self._status_var = tk.StringVar(value="Prêt")
        tk.Label(frame, textvariable=self._status_var,
                 bg=t.BG, fg=t.TEXT_MUTED, font=t.F_SM).pack(anchor="w", pady=(0, 8))

        self._btn = FlatButton(
            frame, text="  Convertir", image=self._icons.convert,
            compound=tk.LEFT, command=self._on_convert,
            bg=t.ACCENT, fg=t.TEXT, padx=20, pady=10)
        self._btn.pack(fill="x")

    # ── API publique ──────────────────────────────────────────────────────────
    def get_dest(self) -> str:
        return self._dst_var.get().strip()

    def update_summary(self, total: int, selected: int):
        self._render_summary(total, selected)

    def set_progress(self, current: int, total: int, filename: str):
        pct = (current / total * 100) if total else 0
        self._progress["value"] = pct
        self._prog_lbl.set(f"{current}/{total}  —  {filename}")
        self._status_var.set(f"Conversion : {filename}")

    def set_status(self, msg: str, color: str = t.TEXT_MUTED):
        self._status_var.set(msg)

    def set_converting(self, converting: bool):
        self._btn.set_state(not converting)
        if converting:
            self._status_var.set("Conversion en cours…")

    def reset_progress(self):
        self._progress["value"] = 0
        self._prog_lbl.set("—")

    # ── Interne ───────────────────────────────────────────────────────────────
    def _browse(self):
        path = filedialog.askdirectory(title="Sélectionner le répertoire de sortie")
        if path:
            self._dst_var.set(path)
