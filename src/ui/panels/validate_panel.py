"""
validate_panel.py — Validation réelle du dataset avec threading et rapport détaillé.
"""
from __future__ import annotations
import threading
import tkinter as tk
from tkinter import filedialog, messagebox
from typing import Callable

from .. import theme as t
from ..widgets import GroupBox, CheckOption, HRule, ProgressSection, FlatButton, make_entry, ScrollableFrame
from ...validator import validate_dataset


class ValidatePanel(tk.Frame):
    """Panneau de validation du dataset."""

    def __init__(self, parent, icons=None,
                 on_validate: Callable | None = None,
                 on_status: Callable[[str], None] | None = None,
                 **kw):
        super().__init__(parent, bg=t.BG, **kw)
        self._icons       = icons
        self._on_validate = on_validate
        self._on_status   = on_status
        self._folder_var  = tk.StringVar(value="/dataset/images")
        self._running     = False
        self._build()

    def _build(self):
        scroll = ScrollableFrame(self, bg=t.BG)
        scroll.pack(fill="both", expand=True)

        container = tk.Frame(scroll.inner, bg=t.BG)
        container.pack(fill="x", expand=True, padx=70, pady=20)
        container.columnconfigure(0, weight=1)

        tk.Label(container, text="Validation du Dataset",
                 bg=t.BG, fg=t.TEXT, font=t.F_TITLE).pack(anchor="w", pady=(0, 4))
        tk.Label(container,
                 text="Vérifiez l'intégrité, la cohérence des formats et la complétude des annotations.",
                 bg=t.BG, fg=t.TEXT_MUTED, font=t.F_BASE).pack(anchor="w", pady=(0, 22))

        # Dossier
        tk.Label(container, text="Dossier du dataset", bg=t.BG, fg=t.TEXT_SUB,
                 font=t.F_BASE_B).pack(anchor="w", pady=(0, 4))
        row_f = tk.Frame(container, bg=t.BG)
        row_f.pack(fill="x")
        make_entry(row_f, textvariable=self._folder_var).pack(
            side="left", fill="x", expand=True, ipady=7, padx=(0, 8))
        ico_folder = getattr(self._icons, "folder", None) if self._icons else None
        FlatButton(row_f, text=" Parcourir", image=ico_folder, command=self._browse,
                   bg=t.SURFACE3, fg=t.TEXT_SUB, padx=10, pady=6).pack(side="right")

        # Vérifications
        checks_box = GroupBox(container, title="Vérifications à effectuer", bg=t.SURFACE)
        checks_box.pack(fill="x", pady=(18, 0))
        self._chk_format  = CheckOption(checks_box.body, "Vérifier les formats d'image présents",
                                         bg=t.SURFACE)
        self._chk_corrupt = CheckOption(checks_box.body, "Détecter les fichiers corrompus (ouverture PIL)",
                                         bg=t.SURFACE)
        self._chk_annots  = CheckOption(checks_box.body, "Signaler les images sans annotation (XML/JSON/TXT)",
                                         bg=t.SURFACE)
        self._chk_dup     = CheckOption(checks_box.body, "Rechercher les doublons (hash MD5)",
                                         bg=t.SURFACE)
        self._chk_empty   = CheckOption(checks_box.body, "Détecter les dossiers vides",
                                         bg=t.SURFACE)
        for w in (self._chk_format, self._chk_corrupt,
                  self._chk_annots, self._chk_dup, self._chk_empty):
            w.pack(anchor="w", pady=2)

        HRule(container).pack(fill="x", pady=(20, 14))

        self._progress = ProgressSection(container, bg=t.BG)
        self._progress.pack(fill="x", pady=(0, 14))

        # Résultat
        result_box = GroupBox(container, title="Résultat de la validation", bg=t.SURFACE)
        result_box.pack(fill="x", pady=(0, 14))
        self._result_frame = result_box.body
        tk.Label(self._result_frame,
                 text="Aucune validation n'a encore été effectuée.",
                 bg=t.SURFACE, fg=t.TEXT_MUTED, font=t.F_BASE,
                 anchor="w").pack(anchor="w")

        ico_act = getattr(self._icons, "act_validate", None) if self._icons else None
        self._btn = FlatButton(container, text="  Lancer la validation",
                               image=ico_act, command=self._start,
                               bg=t.ACCENT, fg=t.SURFACE, padx=24, pady=10)
        self._btn.pack(anchor="w")

    def _browse(self):
        path = filedialog.askdirectory(title="Sélectionner le dossier du dataset")
        if path:
            self._folder_var.set(path)

    def _start(self):
        if self._running:
            return
        folder = self._folder_var.get().strip()
        if not folder:
            messagebox.showwarning("Dossier manquant", "Sélectionnez le dossier du dataset.")
            return

        self._running = True
        self._btn.set_state(False)
        self._progress.reset()
        self._clear_result()
        tk.Label(self._result_frame, text="Analyse en cours…",
                 bg=t.SURFACE, fg=t.TEXT_MUTED, font=t.F_BASE,
                 anchor="w").pack(anchor="w")

        if self._on_status:
            self._on_status("Validation en cours…")

        threading.Thread(target=self._run, args=(folder,), daemon=True).start()

    def _run(self, folder):
        def on_prog(cur, tot, name):
            self.after(0, self._progress.set_progress, cur, tot, f"Analyse {cur}/{tot} — {name}")

        result = validate_dataset(
            folder=folder,
            check_formats=self._chk_format.value,
            check_corrupt=self._chk_corrupt.value,
            check_annotations=self._chk_annots.value,
            check_duplicates=self._chk_dup.value,
            check_empty_dirs=self._chk_empty.value,
            progress_callback=on_prog,
        )
        self.after(0, self._done, result)

    def _done(self, result):
        self._running = False
        self._btn.set_state(True)

        total   = result["total_images"]
        warn    = result["warnings"]
        errs    = result["errors"]

        if self._on_status:
            self._on_status(
                f"Validation terminée : {total} image(s), {warn} avertissement(s)")

        self._progress.set_progress(total, total,
                                    f"{total} image(s) analysée(s)")

        # Affichage du rapport
        self._clear_result()
        self._render_report(result)

    def _clear_result(self):
        for w in self._result_frame.winfo_children():
            w.destroy()

    def _render_report(self, r: dict):
        total   = r["total_images"]
        formats = r["formats"]
        corrupt = r["corrupt"]
        missing = r["missing_annots"]
        dups    = r["duplicates"]
        empty   = r["empty_dirs"]
        errs    = r["errors"]

        ok_color  = t.SUCCESS
        bad_color = t.DANGER
        warn_color = t.WARNING

        def row(label, value, color=t.TEXT_SUB):
            f = tk.Frame(self._result_frame, bg=t.SURFACE)
            f.pack(fill="x", pady=2)
            tk.Label(f, text=label, bg=t.SURFACE, fg=t.TEXT_MUTED,
                     font=t.F_SM, width=32, anchor="w").pack(side="left")
            tk.Label(f, text=value, bg=t.SURFACE, fg=color,
                     font=t.F_BASE_B, anchor="w").pack(side="left")

        row("Images analysées :", str(total),
            ok_color if total > 0 else warn_color)

        if formats:
            fmt_str = "  ".join(f"{k.upper()} ({v})" for k, v in sorted(formats.items()))
            row("Formats détectés :", fmt_str)

        row("Fichiers corrompus :",
            f"{len(corrupt)} ✔" if not corrupt else f"{len(corrupt)} fichier(s) !",
            ok_color if not corrupt else bad_color)

        row("Annotations manquantes :",
            f"{len(missing)} ✔" if not missing else f"{len(missing)} image(s) sans annotation",
            ok_color if not missing else warn_color)

        row("Groupes de doublons :",
            f"{len(dups)} ✔" if not dups else f"{len(dups)} groupe(s)",
            ok_color if not dups else warn_color)

        row("Dossiers vides :",
            f"{len(empty)} ✔" if not empty else f"{len(empty)} dossier(s)",
            ok_color if not empty else warn_color)

        if errs:
            row("Erreurs d'analyse :", f"{len(errs)}", bad_color)

        # Verdict final
        HRule(self._result_frame).pack(fill="x", pady=(8, 6))
        if not corrupt and not errs:
            verdict = "✔  Dataset valide — aucune anomalie critique détectée."
            vcol    = ok_color
        else:
            verdict = f"⚠  {len(corrupt)} fichier(s) corrompu(s) détecté(s)."
            vcol    = bad_color

        tk.Label(self._result_frame, text=verdict,
                 bg=t.SURFACE, fg=vcol, font=t.F_MD_B, anchor="w").pack(anchor="w")

        # Détails doublons
        if dups:
            tk.Label(self._result_frame, text="\nDoublons :",
                     bg=t.SURFACE, fg=warn_color, font=t.F_BASE_B).pack(anchor="w")
            for group in dups[:5]:
                for p in group:
                    tk.Label(self._result_frame, text=f"  · {p}",
                             bg=t.SURFACE, fg=t.TEXT_MUTED,
                             font=t.F_SM, anchor="w").pack(anchor="w")
