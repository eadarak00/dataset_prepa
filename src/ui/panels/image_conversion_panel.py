"""
image_conversion_panel.py — Conversion réelle multi-formats avec threading.
Option : séparation images / annotations dans des sous-dossiers dédiés.
"""
from __future__ import annotations
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from typing import Callable

from .. import theme as t
from ..widgets import GroupBox, CheckOption, HRule, ProgressSection, FlatButton, make_entry, ScrollableFrame, create_new_folder_dialog
from ...converter import convert_folder, scan_images, check_colocated, EXT_MAP


class ImageConversionPanel(tk.Frame):
    """Panneau de conversion de format d'image."""

    def __init__(self, parent, icons=None,
                 on_convert: Callable | None = None,
                 on_status: Callable[[str], None] | None = None,
                 **kw):
        super().__init__(parent, bg=t.BG, **kw)
        self._icons      = icons
        self._on_convert = on_convert
        self._on_status  = on_status
        self._src_var    = tk.StringVar(value="")
        self._dst_var    = tk.StringVar(value="")
        self._from_var   = tk.StringVar(value="Tous (Auto)")
        self._to_var     = tk.StringVar(value="PNG")
        self._running    = False
        self._has_annotations = False
        self._build()

    # ── Construction ──────────────────────────────────────────────────────────
    def _build(self):
        scroll = ScrollableFrame(self, bg=t.BG)
        scroll.pack(fill="both", expand=True)

        container = tk.Frame(scroll.inner, bg=t.BG)
        container.pack(fill="x", expand=True, padx=70, pady=20)
        container.columnconfigure(0, weight=1)

        # ── Titre ─────────────────────────────────────────────────────────────
        tk.Label(container, text="Conversion de Format d'Image",
                 bg=t.BG, fg=t.TEXT, font=t.F_TITLE).pack(anchor="w", pady=(0, 4))
        tk.Label(container,
                 text="Convertissez vos images entre différents formats en préservant la qualité et les annotations.",
                 bg=t.BG, fg=t.TEXT_MUTED, font=t.F_BASE,
                 wraplength=750, justify="left").pack(anchor="w", pady=(0, 22))

        # ── Dossier source ────────────────────────────────────────────────────
        self._build_folder_row(container, "Dataset source", self._src_var,
                               lambda: self._browse(self._src_var, "Sélectionner le dossier source"))

        # Compteur + indicateur d'annotations co-localisées
        self._count_lbl = tk.Label(container, text="",
                                   bg=t.BG, fg=t.TEXT_MUTED, font=t.F_SM)
        self._count_lbl.pack(anchor="w", pady=(4, 0))

        self._annot_status_lbl = tk.Label(container, text="",
                                          bg=t.BG, font=t.F_SM)
        self._annot_status_lbl.pack(anchor="w", pady=(2, 0))

        # ── Sélecteurs de format ───────────────────────────────────────────────
        self._build_format_row(container)

        # ── Options ───────────────────────────────────────────────────────────
        opts = GroupBox(container, title="Options", bg=t.SURFACE)
        opts.pack(fill="x", pady=(16, 0))

        self._chk_quality  = CheckOption(opts.body, "Préserver la qualité d'image",
                                          tooltip="Conserve la résolution et la qualité d'origine",
                                          bg=t.SURFACE)
        self._chk_annots   = CheckOption(opts.body, "Conserver les annotations (XML / JSON / TXT)",
                                          tooltip="Copie automatiquement les annotations associées",
                                          bg=t.SURFACE)
        self._chk_names    = CheckOption(opts.body, "Maintenir les noms de fichiers",
                                          tooltip="Conserve les mêmes noms de fichiers (changement d'extension uniquement)",
                                          bg=t.SURFACE)
        self._chk_separate = CheckOption(opts.body,
                                          "Organiser la sortie avec sous-dossiers : images/ et annotations/",
                                          tooltip="Isole les fichiers dans destination/images et destination/annotations",
                                          value=False, bg=t.SURFACE)

        for w in (self._chk_quality, self._chk_annots, self._chk_names, self._chk_separate):
            w.pack(anchor="w", pady=2)

        # Note explicative sur l'organisation des sous-dossiers
        self._sep_note = tk.Label(opts.body,
                                  text="ℹ Cette option isole uniquement les images converties et leurs annotations "
                                       "dans deux sous-dossiers (images/ et annotations/).\n"
                                       "   Pour répartir votre dataset en sous-ensembles (train / val / test), "
                                       "utilisez l'outil 'Dataset Split'.",
                                  bg=t.SURFACE, fg=t.TEXT_MUTED,
                                  font=t.F_SM, wraplength=650, justify="left")
        self._sep_note.pack(anchor="w", padx=(20, 0), pady=(0, 4))

        # Prévisualisation de la structure de sortie (visible quand option active)
        self._preview_box = GroupBox(opts.body,
                                     title="Structure de destination (Conversion)",
                                     bg=t.SURFACE2, padx=12, pady=8)
        self._build_structure_preview(self._preview_box.body)

        # Active/désactive l'affichage de la prévisualisation
        self._chk_separate._var.trace_add("write", lambda *_: self._toggle_preview())
        self._toggle_preview()

        # Règle 2 : la modification de "Conserver les annotations" met à jour l'état de "Séparer les annotations"
        self._chk_annots.trace_add(lambda _: self._update_options_state())

        # ── Dossier destination ───────────────────────────────────────────────
        self._build_folder_row(container, "Dossier de destination", self._dst_var,
                               lambda: self._browse(self._dst_var, "Sélectionner le dossier de destination"),
                               top_pad=16, is_output=True)

        HRule(container).pack(fill="x", pady=(22, 14))

        # ── Progression ───────────────────────────────────────────────────────
        self._progress = ProgressSection(container, bg=t.BG)
        self._progress.pack(fill="x", pady=(0, 14))

        # ── Bouton action ─────────────────────────────────────────────────────
        btn_row = tk.Frame(container, bg=t.BG)
        btn_row.pack(anchor="w", fill="x")

        ico = getattr(self._icons, "act_convert", None) if self._icons else None
        self._btn = FlatButton(btn_row, text="  Convertir les images",
                               image=ico, command=self._start,
                               bg=t.ACCENT, fg=t.SURFACE, padx=24, pady=10)
        self._btn.pack(side="left")

        # Bouton de vérification préalable
        self._btn_check = FlatButton(btn_row, text="  Vérifier les annotations",
                                     command=self._check_annotations,
                                     bg=t.SURFACE3, fg=t.TEXT_SUB, padx=16, pady=10)
        self._btn_check.pack(side="left", padx=(12, 0))

        # Traces
        self._src_var.trace_add("write",  lambda *_: self._update_count())
        self._from_var.trace_add("write", lambda *_: self._update_count())

        # Application de l'état initial des options
        self._update_options_state()

    def _update_options_state(self):
        """Met à jour l'activation des options selon les 2 règles :
        1. Pas d'annotations dans le même dossier => "Conserver" et "Séparer" désactivés.
        2. Option "Conserver" décochée => Option "Séparer" désactivée.
        """
        if not self._has_annotations:
            self._chk_annots.set_enabled(False)
            self._chk_separate.set_enabled(False)
        else:
            self._chk_annots.set_enabled(True)
            if self._chk_annots.value:
                self._chk_separate.set_enabled(True)
            else:
                self._chk_separate.set_enabled(False)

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

    def _build_format_row(self, parent):
        from_formats = ["Tous (Auto)", "BMP", "PNG", "JPEG", "TIFF", "WEBP"]
        to_formats   = ["PNG", "JPEG", "BMP", "TIFF", "WEBP"]
        row = tk.Frame(parent, bg=t.BG)
        row.pack(anchor="w", pady=(18, 0))
        tk.Label(row, text="De :", bg=t.BG, fg=t.TEXT_SUB,
                 font=t.F_BASE_B).pack(side="left", padx=(0, 6))
        ttk.Combobox(row, textvariable=self._from_var, values=from_formats,
                     state="readonly", width=12,
                     style="App.TCombobox").pack(side="left", ipady=4)
        tk.Label(row, text="→", bg=t.BG, fg=t.ACCENT,
                 font=(t.FONT, 14, "bold")).pack(side="left", padx=16)
        tk.Label(row, text="Vers :", bg=t.BG, fg=t.TEXT_SUB,
                 font=t.F_BASE_B).pack(side="left", padx=(0, 6))
        ttk.Combobox(row, textvariable=self._to_var, values=to_formats,
                     state="readonly", width=10,
                     style="App.TCombobox").pack(side="left", ipady=4)

    def _build_structure_preview(self, parent):
        """Arbre montrant la structure de sortie quand séparation active."""
        dst_label = self._dst_var.get() or "destination/"
        lines = [
            ("destination/",          t.TEXT),
            ("  ├── images/",          t.ACCENT),
            ("  │     ├── img_001.png",t.ACCENT),
            ("  │     └── img_002.png",t.ACCENT),
            ("  └── annotations/",     t.SUCCESS),
            ("        ├── img_001.xml",t.SUCCESS),
            ("        └── img_002.xml",t.SUCCESS),
        ]
        for text, color in lines:
            tk.Label(parent, text=text, bg=t.SURFACE2, fg=color,
                     font=(t.FONT, 9), anchor="w").pack(anchor="w", pady=1)

    def _toggle_preview(self):
        """Affiche ou masque la prévisualisation de structure selon l'option."""
        if self._chk_separate.value:
            self._preview_box.pack(fill="x", padx=(20, 0), pady=(6, 0))
        else:
            self._preview_box.pack_forget()

    # ── Logique ───────────────────────────────────────────────────────────────
    def _browse(self, var, title):
        path = filedialog.askdirectory(title=title)
        if path:
            var.set(path)

    def _update_count(self):
        """Met à jour le compteur de fichiers et l'état des annotations."""
        src = self._src_var.get().strip()
        fmt = self._from_var.get()
        if not src:
            self._count_lbl.config(text="")
            self._annot_status_lbl.config(text="")
            self._has_annotations = False
            self._update_options_state()
            return

        files = scan_images(src, fmt)
        n = len(files)
        self._count_lbl.config(
            text=f"{n} fichier(s) {fmt} détecté(s)" if n else f"Aucun fichier {fmt} trouvé dans ce dossier",
            fg=t.TEXT_MUTED if n else t.DANGER)

        # Aperçu rapide des annotations (sans bloquer l'UI)
        if n > 0:
            threading.Thread(target=self._async_check_annot, args=(src, fmt),
                             daemon=True).start()
        else:
            self._annot_status_lbl.config(text="")
            self._has_annotations = False
            self._update_options_state()

    def _async_check_annot(self, src, fmt):
        """Vérifie les annotations en arrière-plan et met à jour les options et le label."""
        result = check_colocated(src, fmt)
        total  = result["total"]
        with_a = result["with_annot"]
        types  = ", ".join(sorted(result["ann_types"])) or "—"

        self._has_annotations = (with_a > 0)
        self.after(0, self._update_options_state)

        if total == 0:
            return
        if with_a == 0:
            msg   = f"Aucune annotation trouvée côte à côte avec les images."
            color = t.TEXT_MUTED
        elif with_a < total:
            msg   = f"⚠  {with_a}/{total} images ont une annotation ({types})"
            color = t.WARNING
        else:
            msg   = f"✔  {with_a}/{total} images ont une annotation ({types})"
            color = t.SUCCESS

        self.after(0, self._annot_status_lbl.config,
                   {"text": msg, "fg": color})

    def _check_annotations(self):
        """Vérification détaillée des annotations (bouton dédié)."""
        src = self._src_var.get().strip()
        fmt = self._from_var.get()
        if not src:
            messagebox.showwarning("Dossier manquant",
                                   "Sélectionnez d'abord le dossier source.")
            return

        result = check_colocated(src, fmt)
        total   = result["total"]
        with_a  = result["with_annot"]
        without = result["without_annot"]
        types   = ", ".join(sorted(result["ann_types"])) or "aucune"

        if total == 0:
            messagebox.showwarning("Aucune image",
                                   f"Aucune image {fmt} trouvée dans :\n{src}")
            return

        if not without:
            messagebox.showinfo(
                "Vérification des annotations",
                f"✔  Toutes les images ont une annotation co-localisée.\n\n"
                f"  Images       : {total}\n"
                f"  Avec annotation : {with_a}\n"
                f"  Types trouvés   : {types}\n\n"
                f"La séparation images/annotations peut être activée."
            )
        else:
            sample = "\n".join(f"  · {n}" for n in without[:10])
            more   = f"\n  … et {len(without) - 10} autre(s)" if len(without) > 10 else ""
            messagebox.showwarning(
                "Annotations manquantes",
                f"⚠  {len(without)}/{total} image(s) n'ont pas d'annotation.\n\n"
                f"Images sans annotation :\n{sample}{more}\n\n"
                f"Types trouvés : {types}\n\n"
                f"Assurez-vous que les fichiers d'annotation (.xml/.json/.txt) "
                f"se trouvent dans le même dossier que les images et portent le même nom."
            )

    def _start(self):
        if self._running:
            return
        src = self._src_var.get().strip()
        dst = self._dst_var.get().strip()
        if not src:
            messagebox.showwarning("Dossier manquant",
                                   "Veuillez sélectionner un dossier source.")
            return
        if not dst:
            messagebox.showwarning("Dossier manquant",
                                   "Veuillez sélectionner un dossier de destination.")
            return
        if self._from_var.get() == self._to_var.get() and "Tous" not in self._from_var.get():
            messagebox.showwarning("Format identique",
                                   "Le format source et de destination sont identiques.")
            return

        fmt_from_val = "" if "Tous" in self._from_var.get() else self._from_var.get()

        # Avertissement si conversion sur place (même dossier)
        try:
            if Path(src).resolve() == Path(dst).resolve() and not self._chk_separate.value:
                if not messagebox.askyesno(
                    "Écraser les anciens fichiers ?",
                    "⚠ Le dossier de destination est identique au dossier source.\n\n"
                    "Les anciens fichiers d'images originaux seront remplacés / écrasés par le nouveau format.\n\n"
                    "Voulez-vous vraiment continuer ?"
                ):
                    return
        except Exception:
            pass

        # Si séparation demandée, vérifier la co-localisation avant
        if self._chk_separate.value and self._chk_annots.value:
            result = check_colocated(src, fmt_from_val)
            if result["with_annot"] == 0 and result["total"] > 0:
                if not messagebox.askyesno(
                    "Aucune annotation détectée",
                    "L'option de séparation est activée mais aucune annotation n'a été "
                    "trouvée côte à côte avec les images.\n\n"
                    "Continuer quand même (seules les images seront copiées dans images/) ?"
                ):
                    return

        self._running = True
        self._btn.set_state(False)
        self._btn_check.set_state(False)
        self._progress.reset()
        if self._on_status:
            self._on_status("Conversion en cours…")

        threading.Thread(target=self._run, args=(src, dst), daemon=True).start()

    def _run(self, src, dst):
        def on_prog(cur, tot, name):
            self.after(0, self._progress.set_progress, cur, tot, f"{cur} / {tot} — {name}")

        fmt_from_val = "" if "Tous" in self._from_var.get() else self._from_var.get()

        result = convert_folder(
            src_dir=src,
            dst_dir=dst,
            fmt_from=fmt_from_val,
            fmt_to=self._to_var.get(),
            keep_annotations=self._chk_annots.value,
            separate_annotations=self._chk_separate.value,
            progress_callback=on_prog,
        )
        self.after(0, self._done, result)

    def _done(self, result):
        self._running = False
        self._btn.set_state(True)
        self._btn_check.set_state(True)

        c    = result["converted"]
        s    = result["skipped"]
        a    = result.get("annotations", 0)
        errs = result["errors"]

        if self._on_status:
            self._on_status(f"Conversion terminée : {c} image(s)")

        if errs:
            details = "\n".join(errs[:10])
            messagebox.showerror(
                "Erreurs de conversion",
                f"{c} image(s) convertie(s), {s} ignorée(s).\n\nErreurs :\n{details}")
        else:
            sep_info = (f"\n\n📁 Structure de sortie :\n"
                        f"   images/       ← {c} image(s)\n"
                        f"   annotations/  ← {a} annotation(s)"
                        if self._chk_separate.value else "")
            messagebox.showinfo(
                "Conversion terminée",
                f"✔  {c} image(s) convertie(s) avec succès."
                f"\n   Annotations copiées : {a}{sep_info}")

        self._progress.set_progress(c, c, f"Terminé — {c} image(s) · {a} annotation(s)")
