"""
source_panel.py — Panneau gauche : gestion des répertoires sources et liste de fichiers.
"""
from __future__ import annotations
import tkinter as tk
from pathlib import Path
from typing import Callable

from ..  import theme as t
from ..widgets import Card, FlatButton, HRule, ScrollableFrame, SectionHeader


def _scan_bmp(folder: Path) -> list[Path]:
    files = sorted(folder.glob("*.bmp")) + sorted(folder.glob("*.BMP"))
    return sorted(set(files), key=lambda f: f.name.lower())


class SourcePanel(tk.Frame):
    """
    Panneau gauche en deux sections :
    - Liste des répertoires sources (ajout / suppression)
    - Liste des fichiers BMP détectés avec cases à cocher
    """

    def __init__(self, parent, icons, on_selection_change: Callable[[], None], **kw):
        super().__init__(parent, bg=t.BG, **kw)
        self._icons   = icons
        self._on_change = on_selection_change
        self._dirs: list[Path]              = []
        self._vars: dict[str, tk.BooleanVar] = {}
        self._all_files: list[Path]          = []
        self._build()

    # ── Construction ──────────────────────────────────────────────────────────
    def _build(self):
        self.grid_rowconfigure(0, weight=0)
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self._build_dir_card()
        self._build_file_card()

    def _build_dir_card(self):
        card = Card(self, title="Répertoires sources")
        card.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        body = card.body

        # Bouton Ajouter
        FlatButton(body, text="  Ajouter un répertoire",
                   image=self._icons.folder_add,
                   compound=tk.LEFT,
                   command=self._add_dir,
                   bg=t.ACCENT).pack(anchor="w", pady=(0, 10))

        # Liste des répertoires
        self._dir_list_frame = tk.Frame(body, bg=t.SURFACE)
        self._dir_list_frame.pack(fill="x")
        self._render_dir_list()

    def _build_file_card(self):
        card = Card(self, title="Fichiers BMP détectés")
        card.grid(row=1, column=0, sticky="nsew")
        body = card.body

        # Barre d'actions
        bar = tk.Frame(body, bg=t.SURFACE)
        bar.pack(fill="x", pady=(0, 8))

        FlatButton(bar, image=self._icons.check_all, text="  Tout sélectionner",
                   compound=tk.LEFT, command=self._select_all,
                   bg=t.SURFACE3, fg=t.TEXT_SUB, padx=10, pady=5
                   ).pack(side="left")
        tk.Frame(bar, bg=t.BG, width=6).pack(side="left")
        FlatButton(bar, image=self._icons.uncheck_all, text="  Désélectionner",
                   compound=tk.LEFT, command=self._deselect_all,
                   bg=t.SURFACE3, fg=t.TEXT_SUB, padx=10, pady=5
                   ).pack(side="left")

        self._count_var = tk.StringVar(value="0 fichier(s)")
        tk.Label(bar, textvariable=self._count_var,
                 bg=t.SURFACE, fg=t.TEXT_MUTED, font=t.F_SM).pack(side="right")

        # ScrollableFrame pour la liste
        self._scroll = ScrollableFrame(body, bg=t.SURFACE2)
        self._scroll.pack(fill="both", expand=True)

    # ── Gestion des répertoires ───────────────────────────────────────────────
    def _add_dir(self):
        from tkinter import filedialog
        path = filedialog.askdirectory(title="Sélectionner un répertoire source")
        if not path:
            return
        p = Path(path)
        if p in self._dirs:
            return
        self._dirs.append(p)
        self._render_dir_list()
        self._rebuild_file_list()

    def _remove_dir(self, path: Path):
        self._dirs.remove(path)
        self._render_dir_list()
        self._rebuild_file_list()

    def _render_dir_list(self):
        for w in self._dir_list_frame.winfo_children():
            w.destroy()

        if not self._dirs:
            tk.Label(self._dir_list_frame, text="Aucun répertoire ajouté.",
                     bg=t.SURFACE, fg=t.TEXT_MUTED, font=t.F_SM).pack(anchor="w")
            return

        for p in self._dirs:
            row = tk.Frame(self._dir_list_frame, bg=t.SURFACE2, pady=5, padx=10)
            row.pack(fill="x", pady=2)

            tk.Label(row, image=self._icons.folder_browse, bg=t.SURFACE2).pack(side="left", padx=(0, 8))
            tk.Label(row, text=str(p), bg=t.SURFACE2, fg=t.TEXT_SUB,
                     font=t.F_BASE, anchor="w", wraplength=300).pack(side="left", fill="x", expand=True)

            btn = tk.Label(row, image=self._icons.remove, bg=t.SURFACE2, cursor="hand2")
            btn.pack(side="right")
            btn.bind("<Button-1>", lambda _, _p=p: self._remove_dir(_p))

    # ── Gestion de la liste de fichiers ───────────────────────────────────────
    def _rebuild_file_list(self):
        self._vars.clear()
        self._all_files.clear()

        for d in self._dirs:
            self._all_files.extend(_scan_bmp(d))

        self._all_files = sorted(set(self._all_files), key=lambda f: f.name.lower())
        self._scroll.clear()

        if not self._all_files:
            tk.Label(self._scroll.inner,
                     text="Aucun fichier .bmp trouvé.",
                     bg=t.SURFACE2, fg=t.WARNING, font=t.F_BASE,
                     pady=20).pack()
            self._update_count()
            return

        for bmp in self._all_files:
            var = tk.BooleanVar(value=True)
            self._vars[bmp.name] = var

            row = tk.Frame(self._scroll.inner, bg=t.SURFACE2, pady=5, padx=12)
            row.pack(fill="x")

            cb = tk.Checkbutton(row, variable=var, bg=t.SURFACE2,
                                activebackground=t.SURFACE2, selectcolor=t.SURFACE3,
                                command=self._update_count)
            cb.pack(side="left")

            tk.Label(row, text=bmp.name, bg=t.SURFACE2, fg=t.TEXT,
                     font=t.F_BASE, anchor="w").pack(side="left", fill="x", expand=True)

            # Sous-chemin (répertoire parent)
            tk.Label(row, text=bmp.parent.name, bg=t.SURFACE2,
                     fg=t.TEXT_MUTED, font=t.F_SM).pack(side="right")

            HRule(self._scroll.inner).pack(fill="x")

        self._update_count()

    def _select_all(self):
        for v in self._vars.values():
            v.set(True)
        self._update_count()

    def _deselect_all(self):
        for v in self._vars.values():
            v.set(False)
        self._update_count()

    def _update_count(self):
        sel   = sum(v.get() for v in self._vars.values())
        total = len(self._vars)
        self._count_var.set(f"{sel} / {total} sélectionné(s)")
        self._on_change()

    # ── API publique ──────────────────────────────────────────────────────────
    def get_selected_files(self) -> list[str]:
        return [str(f) for f in self._all_files
                if self._vars.get(f.name, tk.BooleanVar()).get()]

    def get_stats(self) -> tuple[int, int]:
        """Retourne (total, sélectionnés)."""
        sel = sum(v.get() for v in self._vars.values())
        return len(self._vars), sel
