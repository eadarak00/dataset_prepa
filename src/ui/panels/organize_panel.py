"""
organize_panel.py — Organisation réelle du dataset avec threading.
"""
from __future__ import annotations
import threading
import tkinter as tk
from tkinter import filedialog, messagebox
from typing import Callable

from .. import theme as t
from ..widgets import GroupBox, CheckOption, HRule, ProgressSection, FlatButton, make_entry, ScrollableFrame, create_new_folder_dialog
from ...organizer import organize_dataset


class OrganizePanel(tk.Frame):
    """Panneau d'organisation du dataset."""

    def __init__(self, parent, icons=None,
                 on_organize: Callable | None = None,
                 on_status: Callable[[str], None] | None = None,
                 **kw):
        super().__init__(parent, bg=t.BG, **kw)
        self._icons       = icons
        self._on_organize = on_organize
        self._on_status   = on_status
        self._folder_var  = tk.StringVar(value="")
        self._output_var  = tk.StringVar(value="")
        self._strategy_var = tk.StringVar(value="par_classe")
        self._running     = False
        self._build()

    def _build(self):
        scroll = ScrollableFrame(self, bg=t.BG)
        scroll.pack(fill="both", expand=True)

        container = tk.Frame(scroll.inner, bg=t.BG)
        container.pack(fill="x", expand=True, padx=70, pady=20)
        container.columnconfigure(0, weight=1)

        tk.Label(container, text="Organisation du Dataset",
                 bg=t.BG, fg=t.TEXT, font=t.F_TITLE).pack(anchor="w", pady=(0, 4))
        tk.Label(container,
                 text="Triez et organisez automatiquement vos fichiers dans une structure claire.",
                 bg=t.BG, fg=t.TEXT_MUTED, font=t.F_BASE).pack(anchor="w", pady=(0, 22))

        self._build_folder_row(container, "Dossier source", self._folder_var,
                               lambda: self._browse(self._folder_var, "Dossier source"))

        strat_box = GroupBox(container, title="Stratégie d'organisation", bg=t.SURFACE)
        strat_box.pack(fill="x", pady=(18, 0))
        self._build_strategy(strat_box.body)

        opts_box = GroupBox(container, title="Options", bg=t.SURFACE)
        opts_box.pack(fill="x", pady=(14, 0))
        self._chk_copy    = CheckOption(opts_box.body,
                                        "Copier les fichiers (conserver les originaux)",
                                        bg=t.SURFACE)
        self._chk_anns    = CheckOption(opts_box.body,
                                        "Déplacer les annotations avec les images",
                                        bg=t.SURFACE)
        self._chk_flatten = CheckOption(opts_box.body,
                                        "Aplatir les sous-répertoires",
                                        value=False, bg=t.SURFACE)
        for w in (self._chk_copy, self._chk_anns, self._chk_flatten):
            w.pack(anchor="w", pady=2)

        self._build_folder_row(container, "Dossier de sortie", self._output_var,
                               lambda: self._browse(self._output_var, "Dossier de sortie"),
                               top_pad=14, is_output=True)

        HRule(container).pack(fill="x", pady=(20, 14))

        self._progress = ProgressSection(container, bg=t.BG)
        self._progress.pack(fill="x", pady=(0, 14))

        ico_act = getattr(self._icons, "act_organize", None) if self._icons else None
        self._btn = FlatButton(container, text="  Organiser le dataset",
                               image=ico_act, command=self._start,
                               bg=t.ACCENT, fg=t.SURFACE, padx=24, pady=10)
        self._btn.pack(anchor="w")

    def _build_folder_row(self, parent, label, var, cmd, top_pad=0, is_output=False):
        tk.Label(parent, text=label, bg=t.BG, fg=t.TEXT_SUB,
                 font=t.F_BASE_B).pack(anchor="w", pady=(top_pad, 4))
        row = tk.Frame(parent, bg=t.BG)
        row.pack(fill="x")
        make_entry(row, textvariable=var,
                   tooltip="Glissez-déposez un dossier ici ou cliquez Parcourir").pack(
            side="left", fill="x", expand=True, ipady=7, padx=(0, 8))
        ico = getattr(self._icons, "folder", None) if self._icons else None

        if is_output:
            FlatButton(row, text="➕ Créer dossier", command=lambda: create_new_folder_dialog(self, var),
                       bg=t.ACCENT, fg=t.SURFACE, padx=10, pady=6,
                       tooltip="Créer un nouveau dossier propre immédiatement").pack(side="right", padx=(6, 0))

        FlatButton(row, text=" Parcourir", image=ico, command=cmd,
                   bg=t.SURFACE3, fg=t.TEXT_SUB, padx=10, pady=6,
                   tooltip="Parcourir l'explorateur de fichiers").pack(side="right")

    def _build_strategy(self, parent):
        strategies = [
            ("Par classe (sous-dossiers existants)", "par_classe"),
            ("Par format d'image",                  "par_format"),
            ("Par date de modification",            "par_date"),
            ("Structure plate (aucun sous-dossier)","plat"),
        ]
        for label, value in strategies:
            tk.Radiobutton(parent, text=label, variable=self._strategy_var, value=value,
                           bg=t.SURFACE, fg=t.TEXT_SUB, font=t.F_BASE,
                           activebackground=t.SURFACE, selectcolor=t.SURFACE2,
                           highlightthickness=0).pack(anchor="w", pady=2)

    def _browse(self, var, title):
        path = filedialog.askdirectory(title=title)
        if path:
            var.set(path)

    def _start(self):
        if self._running:
            return
        src = self._folder_var.get().strip()
        dst = self._output_var.get().strip()
        if not src:
            messagebox.showwarning("Dossier manquant", "Sélectionnez un dossier source.")
            return
        if not dst:
            messagebox.showwarning("Dossier manquant", "Sélectionnez un dossier de sortie.")
            return

        self._running = True
        self._btn.set_state(False)
        self._progress.reset()
        if self._on_status:
            self._on_status("Organisation en cours…")

        threading.Thread(target=self._run, args=(src, dst), daemon=True).start()

    def _run(self, src, dst):
        def on_prog(cur, tot, name):
            self.after(0, self._progress.set_progress, cur, tot, f"{cur} / {tot} — {name}")

        result = organize_dataset(
            src_dir=src,
            dst_dir=dst,
            strategy=self._strategy_var.get(),
            copy_files=self._chk_copy.value,
            move_annotations=self._chk_anns.value,
            flatten=self._chk_flatten.value,
            progress_callback=on_prog,
        )
        self.after(0, self._done, result)

    def _done(self, result):
        self._running = False
        self._btn.set_state(True)
        moved = result["moved"]
        errs  = result["errors"]

        if self._on_status:
            self._on_status(f"Organisation terminée : {moved} fichier(s)")

        if errs:
            messagebox.showerror("Erreurs d'organisation",
                                 f"{moved} fichier(s) organisé(s).\n\n" + "\n".join(errs[:10]))
        else:
            messagebox.showinfo("Organisation terminée",
                                f"✔  {moved} fichier(s) organisé(s) avec succès.")

        self._progress.set_progress(moved, moved, f"Terminé — {moved} fichier(s)")
