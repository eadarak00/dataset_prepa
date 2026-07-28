"""
dataset_split_panel.py — Séparation réelle train/val/test avec vérification live à 100% et support des annotations.
"""
from __future__ import annotations
import threading
import tkinter as tk
from tkinter import filedialog, messagebox
from typing import Callable

from .. import theme as t
from ..widgets import GroupBox, CheckOption, HRule, ProgressSection, FlatButton, make_entry, ScrollableFrame, create_new_folder_dialog
from ...splitter import split_dataset
from ...converter import check_colocated, scan_images


class DatasetSplitPanel(tk.Frame):
    """Panneau de séparation train / val / test."""

    def __init__(self, parent, icons=None,
                 on_split: Callable | None = None,
                 on_status: Callable[[str], None] | None = None,
                 **kw):
        super().__init__(parent, bg=t.BG, **kw)
        self._icons       = icons
        self._on_split    = on_split
        self._on_status   = on_status
        self._folder_var  = tk.StringVar(value="")
        self._annot_var   = tk.StringVar(value="")
        self._output_var  = tk.StringVar(value="")
        self._train_var   = tk.IntVar(value=70)
        self._val_var     = tk.IntVar(value=20)
        self._test_var    = tk.IntVar(value=10)
        self._running     = False

        # Écouteurs en live sur les variables de pourcentages
        self._train_var.trace_add("write", lambda *_: self._update_pct_status())
        self._val_var.trace_add("write",   lambda *_: self._update_pct_status())
        self._test_var.trace_add("write",  lambda *_: self._update_pct_status())

        # Écouteurs sur les dossiers pour détection des annotations
        self._folder_var.trace_add("write", lambda *_: self._update_annot_status())
        self._annot_var.trace_add("write",  lambda *_: self._update_annot_status())

        self._build()

    def _build(self):
        scroll = ScrollableFrame(self, bg=t.BG)
        scroll.pack(fill="both", expand=True)

        container = tk.Frame(scroll.inner, bg=t.BG)
        container.pack(fill="x", expand=True, padx=70, pady=20)
        container.columnconfigure(0, weight=1)

        # ── Titre ─────────────────────────────────────────────────────────────
        tk.Label(container, text="Séparation du Dataset",
                 bg=t.BG, fg=t.TEXT, font=t.F_TITLE).pack(anchor="w", pady=(0, 4))
        tk.Label(container,
                 text="Divisez votre dataset en sous-ensembles d'entraînement, validation et test avec synchronisation des annotations.",
                 bg=t.BG, fg=t.TEXT_MUTED, font=t.F_BASE,
                 wraplength=750, justify="left").pack(anchor="w", pady=(0, 22))

        # ── Dossier source ────────────────────────────────────────────────────
        self._build_folder_row(container, "Dossier du dataset (images source)", self._folder_var,
                               lambda: self._browse(self._folder_var, "Dossier source"))

        # Statut du nombre de fichiers et d'annotations
        self._count_lbl = tk.Label(container, text="", bg=t.BG, fg=t.TEXT_MUTED, font=t.F_SM)
        self._count_lbl.pack(anchor="w", pady=(4, 0))

        self._annot_status_lbl = tk.Label(container, text="", bg=t.BG, font=t.F_SM)
        self._annot_status_lbl.pack(anchor="w", pady=(2, 0))

        # ── Dossier d'annotations séparé (Optionnel) ──────────────────────────
        self._annot_frame = tk.Frame(container, bg=t.BG)
        self._annot_frame.pack(fill="x", pady=(10, 0))
        self._build_folder_row(self._annot_frame, "Dossier d'annotations (si séparé des images)", self._annot_var,
                               lambda: self._browse(self._annot_var, "Dossier d'annotations"))

        # ── Dossier de sortie ─────────────────────────────────────────────────
        self._build_folder_row(container, "Dossier de sortie", self._output_var,
                               lambda: self._browse(self._output_var, "Dossier de sortie"),
                               top_pad=14, is_output=True)

        # ── Proportions / Ratios ──────────────────────────────────────────────
        ratio_box = GroupBox(container, title="Proportions de séparation", bg=t.SURFACE)
        ratio_box.pack(fill="x", pady=(18, 0))
        self._build_ratios(ratio_box.body)

        # Label d'état du cumul en live (Pastille rouge / verte)
        self._pct_status_lbl = tk.Label(ratio_box.body, text="", bg=t.SURFACE, font=t.F_BASE_B)
        self._pct_status_lbl.pack(anchor="w", pady=(8, 2))

        # ── Options ───────────────────────────────────────────────────────────
        opts_box = GroupBox(container, title="Options", bg=t.SURFACE)
        opts_box.pack(fill="x", pady=(14, 0))

        self._chk_separate_subfolders = CheckOption(
            opts_box.body,
            "Séparer les images et annotations dans chaque sous-ensemble (dossiers images/ et labels/)",
            value=True,
            tooltip="Isole les images dans train/images/ et les annotations dans train/labels/ etc.",
            bg=t.SURFACE
        )
        self._chk_shuffle = CheckOption(
            opts_box.body,
            "Mélange aléatoire des fichiers (random shuffle)",
            value=True,
            tooltip="Mélange aléatoirement les fichiers avant le calcul du ratio pour éviter tout biais d'ordre",
            bg=t.SURFACE
        )
        self._chk_class = CheckOption(
            opts_box.body,
            "Préserver la distribution des classes (sous-dossiers d'origine)",
            value=True,
            tooltip="Conserve les sous-dossiers de catégories d'images dans chaque split",
            bg=t.SURFACE
        )

        for w in (self._chk_separate_subfolders, self._chk_shuffle, self._chk_class):
            w.pack(anchor="w", pady=2)
            w.trace_add(lambda *_: self._refresh_preview())

        # ── Aperçu ────────────────────────────────────────────────────────────
        prev_box = GroupBox(container, title="Aperçu de la structure de sortie", bg=t.SURFACE)
        prev_box.pack(fill="x", pady=(14, 0))
        self._preview_container = prev_box.body
        self._refresh_preview()

        HRule(container).pack(fill="x", pady=(20, 14))

        # ── Progression & Bouton ───────────────────────────────────────────────
        self._progress = ProgressSection(container, bg=t.BG)
        self._progress.pack(fill="x", pady=(0, 14))

        ico_act = getattr(self._icons, "act_split", None) if self._icons else None
        self._btn = FlatButton(container, text="  Séparer le dataset",
                               image=ico_act, command=self._start,
                               bg=t.ACCENT, fg=t.SURFACE, padx=24, pady=10,
                               tooltip="Lance la séparation aléatoire du dataset")
        self._btn.pack(anchor="w")

        # Initialisations des statuts
        self._update_pct_status()
        self._update_annot_status()

    # ── Sous-composants ───────────────────────────────────────────────────────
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

    def _build_ratios(self, parent):
        data = [
            ("Entraînement", self._train_var, t.ACCENT),
            ("Validation",   self._val_var,   t.SUCCESS),
            ("Test",         self._test_var,  t.WARNING),
        ]
        for label, var, color in data:
            row = tk.Frame(parent, bg=t.SURFACE)
            row.pack(fill="x", pady=5)
            tk.Label(row, text=label, bg=t.SURFACE, fg=t.TEXT_SUB,
                     font=t.F_BASE, width=14, anchor="w").pack(side="left")
            tk.Scale(row, variable=var, from_=0, to=100,
                     orient="horizontal", length=220,
                     bg=t.SURFACE, fg=t.TEXT_SUB,
                     troughcolor=t.SURFACE3, activebackground=color,
                     highlightthickness=0, relief="flat",
                     showvalue=False).pack(side="left", padx=(8, 8))
            make_entry(row, textvariable=var, width=4).pack(side="left", ipady=3, padx=(0, 4))
            tk.Label(row, text="%", bg=t.SURFACE, fg=t.TEXT_MUTED,
                     font=t.F_BASE).pack(side="left")

    def _refresh_preview(self):
        """Mets à jour l'aperçu dynamique de la arborescence selon les options choisies."""
        if not hasattr(self, "_preview_container") or not self._preview_container:
            return

        for child in self._preview_container.winfo_children():
            child.destroy()

        if self._chk_separate_subfolders.value:
            lines = [
                ("dossier_sortie/",                                  t.TEXT),
                ("  ├── train/",                                     t.ACCENT),
                ("  │     ├── images/  (fichiers images)",           t.ACCENT),
                ("  │     └── labels/  (fichiers d'annotation)",     t.SUCCESS),
                ("  ├── val/",                                       t.SUCCESS),
                ("  │     ├── images/",                              t.ACCENT),
                ("  │     └── labels/",                              t.SUCCESS),
                ("  └── test/",                                      t.WARNING),
                ("        ├── images/",                              t.ACCENT),
                ("        └── labels/",                              t.SUCCESS),
            ]
        else:
            lines = [
                ("dossier_sortie/",                                  t.TEXT),
                ("  ├── train/ (images + annots mélangés)",          t.ACCENT),
                ("  ├── val/   (images + annots mélangés)",          t.SUCCESS),
                ("  └── test/  (images + annots mélangés)",          t.WARNING),
            ]

        for text, color in lines:
            tk.Label(self._preview_container, text=text, bg=t.SURFACE, fg=color,
                     font=(t.FONT, 9), anchor="w").pack(anchor="w", pady=1)

    # ── Logique & Validation live ─────────────────────────────────────────────
    def _browse(self, var, title):
        path = filedialog.askdirectory(title=title)
        if path:
            var.set(path)

    def _update_pct_status(self):
        """Vérifie la somme des pourcentages en direct."""
        try:
            tr = self._train_var.get()
            va = self._val_var.get()
            te = self._test_var.get()
        except tk.TclError:
            self._pct_status_lbl.config(
                text="⚠ Saisie invalide : les valeurs doivent être des nombres entiers.",
                fg=t.DANGER)
            self._btn.set_state(False)
            return

        if any(v < 0 for v in (tr, va, te)):
            self._pct_status_lbl.config(
                text="⚠ Les pourcentages doivent être supérieurs ou égaux à 0%.",
                fg=t.DANGER)
            self._btn.set_state(False)
            return

        total = tr + va + te

        if total == 100:
            self._pct_status_lbl.config(
                text=f"✔ Cumul des proportions : 100% (Valide : {tr}% Train / {va}% Val / {te}% Test)",
                fg=t.SUCCESS)
            if not self._running:
                self._btn.set_state(True)
        elif total > 100:
            self._pct_status_lbl.config(
                text=f"⚠ Cumul supérieur à 100% : {total}% (Veuillez ajuster pour obtenir exactement 100%)",
                fg=t.DANGER)
            self._btn.set_state(False)
        else:
            self._pct_status_lbl.config(
                text=f"⚠ Cumul inférieur à 100% : {total}% (Veuillez ajuster pour obtenir exactement 100%)",
                fg=t.DANGER)
            self._btn.set_state(False)

    def _update_annot_status(self):
        """Met à jour le compteur d'images et le statut des annotations."""
        src = self._folder_var.get().strip()
        custom_annot = self._annot_var.get().strip()

        if not src:
            self._count_lbl.config(text="")
            self._annot_status_lbl.config(text="")
            return

        files = scan_images(src)
        n = len(files)
        self._count_lbl.config(
            text=f"{n} image(s) détectée(s)" if n else "Aucune image trouvée dans ce dossier",
            fg=t.TEXT_MUTED if n else t.DANGER)

        if n > 0:
            threading.Thread(target=self._async_check_annot, args=(src, custom_annot),
                             daemon=True).start()
        else:
            self._annot_status_lbl.config(text="")

    def _async_check_annot(self, src, custom_annot):
        """Vérification asynchrone des annotations."""
        coloc = check_colocated(src)
        total = coloc["total"]
        with_a = coloc["with_annot"]
        types = ", ".join(sorted(coloc["ann_types"])) or "—"

        if with_a > 0:
            msg = f"✔  {with_a}/{total} images ont des annotations côte-à-côte ({types}) — synchronisées dans le split"
            color = t.SUCCESS
        elif custom_annot:
            msg = f"ℹ  Recherche d'annotations dans le dossier séparé : {custom_annot}"
            color = t.ACCENT
        else:
            msg = "ℹ  Aucune annotation détectée — seules les images seront réparties"
            color = t.TEXT_MUTED

        self.after(0, self._annot_status_lbl.config, {"text": msg, "fg": color})

    # ── Lancement de l'opération ──────────────────────────────────────────────
    def _start(self):
        if self._running:
            return
        src = self._folder_var.get().strip()
        dst = self._output_var.get().strip()
        custom_annot = self._annot_var.get().strip()

        if not src:
            messagebox.showwarning("Dossier manquant", "Veuillez sélectionner le dossier source des images.")
            return
        if not dst:
            messagebox.showwarning("Dossier manquant", "Veuillez sélectionner le dossier de sortie.")
            return

        tr = self._train_var.get()
        va = self._val_var.get()
        te = self._test_var.get()

        if tr + va + te != 100:
            messagebox.showwarning("Pourcentages invalides",
                                   f"Le total des pourcentages est de {tr + va + te}%.\n"
                                   f"Veuillez ajuster les valeurs pour obtenir exactement 100%.")
            return

        # Lecture synchrone des options UI dans le thread Tkinter principal
        shuffle_val = self._chk_shuffle.value
        preserve_classes_val = self._chk_class.value
        separate_subfolders_val = self._chk_separate_subfolders.value

        self._running = True
        self._btn.set_state(False)
        self._progress.reset()
        if self._on_status:
            self._on_status("Séparation en cours…")

        threading.Thread(
            target=self._run,
            args=(src, dst, custom_annot, tr, va, te, shuffle_val, preserve_classes_val, separate_subfolders_val),
            daemon=True
        ).start()

    def _run(self, src, dst, custom_annot, tr, va, te, shuffle_val, preserve_classes_val, separate_subfolders_val):
        def on_prog(cur, tot, name):
            self.after(0, self._progress.set_progress, cur, tot, f"{cur} / {tot} — {name}")

        result = split_dataset(
            src_dir=src,
            dst_dir=dst,
            train_pct=tr,
            val_pct=va,
            test_pct=te,
            shuffle=shuffle_val,
            preserve_classes=preserve_classes_val,
            separate_subfolders=separate_subfolders_val,
            custom_annot_folder=custom_annot,
            progress_callback=on_prog,
        )
        self.after(0, self._done, result)

    def _done(self, result):
        self._running = False
        self._update_pct_status()

        tr, va, te = result["train"], result["val"], result["test"]
        ann = result.get("annotations", 0)
        errs = result["errors"]

        if self._on_status:
            self._on_status(f"Séparation terminée : {tr + va + te} image(s), {ann} annotation(s)")

        if errs:
            messagebox.showerror("Erreurs",
                                 f"Séparation partielle.\n\n" + "\n".join(errs[:10]))
        else:
            details = []
            if tr > 0:
                details.append(f"   • Entraînement (train/) : {tr} image(s)")
            if va > 0:
                details.append(f"   • Validation (val/)     : {va} image(s)")
            else:
                details.append(f"   • Validation (val/)     : 0 (dossier non créé)")
            if te > 0:
                details.append(f"   • Test (test/)           : {te} image(s)")
            else:
                details.append(f"   • Test (test/)           : 0 (dossier non créé)")

            ann_msg = f"\n   Annotations synchronisées : {ann}" if ann > 0 else ""
            messagebox.showinfo("Séparation terminée",
                                f"✔  {tr + va + te} image(s) réparties avec succès :\n\n"
                                + "\n".join(details) +
                                f"{ann_msg}")

        self._progress.set_progress(tr + va + te, tr + va + te,
                                    f"Train {tr} · Val {va} · Test {te} ({ann} annots)")
