"""
rename_panel.py — Renommage réel en masse avec synchronisation des annotations.

Supports :
  - Annotations dans le même dossier (auto-détecté)
  - Annotations dans un dossier séparé (champ optionnel)
  - Images seules sans annotations
"""
from __future__ import annotations
import threading
import tkinter as tk
from tkinter import filedialog, messagebox
from typing import Callable

from .. import theme as t
from ..widgets import GroupBox, HRule, ProgressSection, FlatButton, make_entry, ScrollableFrame
from ...renamer import rename_files, preview_rename, list_files, detect_annotation_mode


class RenamePanel(tk.Frame):
    """Panneau de renommage de fichiers par préfixe + numérotation séquentielle."""

    def __init__(self, parent, icons=None,
                 on_rename: Callable | None = None,
                 on_status: Callable[[str], None] | None = None,
                 **kw):
        super().__init__(parent, bg=t.BG, **kw)
        self._icons       = icons
        self._on_rename   = on_rename
        self._on_status   = on_status
        self._folder_var  = tk.StringVar(value="")
        self._annot_var   = tk.StringVar(value="")
        self._prefix_var  = tk.StringVar(value="image")
        self._start_var   = tk.StringVar(value="001")
        self._pad_var     = tk.StringVar(value="3")
        self._running     = False

        self._prefix_var.trace_add("write", lambda *_: self._refresh_all())
        self._start_var.trace_add("write",  lambda *_: self._refresh_all())
        self._pad_var.trace_add("write",    lambda *_: self._refresh_all())
        self._folder_var.trace_add("write", lambda *_: self._on_folder_change())
        self._annot_var.trace_add("write",  lambda *_: self._refresh_all())

        self._build()

    def _build(self):
        scroll = ScrollableFrame(self, bg=t.BG)
        scroll.pack(fill="both", expand=True)

        container = tk.Frame(scroll.inner, bg=t.BG)
        container.pack(fill="x", expand=True, padx=70, pady=20)
        container.columnconfigure(0, weight=1)

        # ── Titre ─────────────────────────────────────────────────────────────
        tk.Label(container, text="Renommage de Fichiers",
                 bg=t.BG, fg=t.TEXT, font=t.F_TITLE).pack(anchor="w", pady=(0, 4))
        tk.Label(container,
                 text="Renommez les images et leurs annotations associées avec un préfixe et une numérotation séquentielle.",
                 bg=t.BG, fg=t.TEXT_MUTED, font=t.F_BASE,
                 wraplength=750, justify="left").pack(anchor="w", pady=(0, 22))

        # ── Dossier source (images) ───────────────────────────────────────────
        tk.Label(container, text="Dossier des images (source)", bg=t.BG, fg=t.TEXT_SUB,
                 font=t.F_BASE_B).pack(anchor="w", pady=(0, 4))
        row_f = tk.Frame(container, bg=t.BG)
        row_f.pack(fill="x")
        make_entry(row_f, textvariable=self._folder_var).pack(
            side="left", fill="x", expand=True, ipady=7, padx=(0, 8))
        ico_folder = getattr(self._icons, "folder", None) if self._icons else None
        FlatButton(row_f, text=" Parcourir", image=ico_folder,
                   command=lambda: self._browse(self._folder_var, "Dossier des images"),
                   bg=t.SURFACE3, fg=t.TEXT_SUB, padx=10, pady=6).pack(side="right")

        # Compteur d'images + statut des annotations
        self._count_lbl = tk.Label(container, text="", bg=t.BG, fg=t.TEXT_MUTED, font=t.F_SM)
        self._count_lbl.pack(anchor="w", pady=(4, 0))

        self._annot_status_lbl = tk.Label(container, text="", bg=t.BG, font=t.F_SM)
        self._annot_status_lbl.pack(anchor="w", pady=(2, 0))

        # ── Dossier séparé d'annotations (Optionnel) ──────────────────────────
        self._annot_frame = tk.Frame(container, bg=t.BG)
        self._annot_frame.pack(fill="x", pady=(12, 0))

        tk.Label(self._annot_frame, text="Dossier d'annotations (si séparé des images)",
                 bg=t.BG, fg=t.TEXT_SUB, font=t.F_BASE_B).pack(anchor="w", pady=(0, 4))
        row_a = tk.Frame(self._annot_frame, bg=t.BG)
        row_a.pack(fill="x")
        make_entry(row_a, textvariable=self._annot_var).pack(
            side="left", fill="x", expand=True, ipady=7, padx=(0, 8))
        FlatButton(row_a, text=" Parcourir", image=ico_folder,
                   command=lambda: self._browse(self._annot_var, "Dossier d'annotations"),
                   bg=t.SURFACE3, fg=t.TEXT_SUB, padx=10, pady=6).pack(side="right")

        # ── Paramètres de nommage ──────────────────────────────────────────────
        params = GroupBox(container, title="Paramètres de nommage", bg=t.SURFACE)
        params.pack(fill="x", pady=(16, 0))
        self._build_params(params.body)

        # ── Aperçu ────────────────────────────────────────────────────────────
        preview = GroupBox(container, title="Aperçu (5 premiers fichiers)", bg=t.SURFACE)
        preview.pack(fill="x", pady=(14, 0))
        self._preview_frame = preview.body
        self._refresh_all()

        HRule(container).pack(fill="x", pady=(20, 14))

        self._progress = ProgressSection(container, bg=t.BG)
        self._progress.pack(fill="x", pady=(0, 14))

        ico_act = getattr(self._icons, "act_rename", None) if self._icons else None
        self._btn = FlatButton(container, text="  Renommer les fichiers",
                               image=ico_act, command=self._start,
                               bg=t.ACCENT, fg=t.SURFACE, padx=24, pady=10)
        self._btn.pack(anchor="w")

    def _build_params(self, parent):
        fields = [
            ("Préfixe :",          self._prefix_var, 20),
            ("Numéro de départ :", self._start_var,  10),
            ("Largeur (zéros) :",  self._pad_var,     6),
        ]
        for label_text, var, width in fields:
            row = tk.Frame(parent, bg=t.SURFACE)
            row.pack(fill="x", pady=4)
            tk.Label(row, text=label_text, bg=t.SURFACE, fg=t.TEXT_SUB,
                     font=t.F_BASE, width=20, anchor="w").pack(side="left")
            make_entry(row, textvariable=var, width=width).pack(side="left", ipady=6)

    def _browse(self, var, title):
        path = filedialog.askdirectory(title=title)
        if path:
            var.set(path)

    def _on_folder_change(self):
        """Réinitialise le dossier d'annotation si le dossier source change et rafraîchit tout."""
        self._refresh_all()

    def _refresh_all(self):
        folder = self._folder_var.get().strip()
        custom_annot = self._annot_var.get().strip()

        if not folder:
            self._count_lbl.config(text="")
            self._annot_status_lbl.config(text="")
            self._preview_frame_empty()
            return

        # Scan et détection du mode
        mode_info = detect_annotation_mode(folder, custom_annot)
        n = mode_info["total_images"]
        mode = mode_info["mode"]
        count_ann = mode_info["count_with_annot"]
        types = ", ".join(sorted(mode_info["ann_types"])) or "—"

        self._count_lbl.config(
            text=f"{n} image(s) trouvée(s)" if n else "Aucun fichier image trouvé",
            fg=t.TEXT_MUTED if n else t.DANGER)

        if mode == "same_folder":
            self._annot_status_lbl.config(
                text=f"✔  {count_ann}/{n} images ont une annotation dans le même dossier ({types})",
                fg=t.SUCCESS)
        elif mode == "separate_folder":
            self._annot_status_lbl.config(
                text=f"✔  {count_ann}/{n} images ont une annotation associée depuis le dossier séparé ({types})",
                fg=t.ACCENT)
        else:
            self._annot_status_lbl.config(
                text="ℹ  Aucune annotation détectée — seules les images seront renommées",
                fg=t.TEXT_MUTED)

        # Générer l'aperçu réel
        prefix = self._prefix_var.get() or "image"
        try:
            start = int(self._start_var.get())
        except ValueError:
            start = 1
        try:
            pad = max(1, int(self._pad_var.get()))
        except ValueError:
            pad = 3

        pairs = preview_rename(folder, prefix, start, pad, count=5, custom_annot_folder=custom_annot)
        self._render_preview(pairs, prefix, start, pad)

    def _preview_frame_empty(self):
        for w in self._preview_frame.winfo_children():
            w.destroy()
        tk.Label(self._preview_frame, text="Sélectionnez un dossier pour voir l'aperçu.",
                 bg=t.SURFACE, fg=t.TEXT_MUTED, font=t.F_SM).pack(anchor="w", pady=4)

    def _render_preview(self, pairs: list[dict], prefix: str, start: int, pad: int):
        for w in self._preview_frame.winfo_children():
            w.destroy()

        if pairs:
            for item in pairs:
                row = tk.Frame(self._preview_frame, bg=t.SURFACE)
                row.pack(fill="x", pady=2)

                # Image line
                img_text = f"🖼  {item['old_img']}  →  {item['new_img']}"
                tk.Label(row, text=img_text, bg=t.SURFACE, fg=t.ACCENT,
                         font=(t.FONT, 9, "bold"), anchor="w").pack(anchor="w")

                # Annotation line (if present)
                if item["old_ann"]:
                    ann_text = f"    📄  {item['old_ann']}  →  {item['new_ann']}"
                    tk.Label(row, text=ann_text, bg=t.SURFACE, fg=t.SUCCESS,
                             font=(t.FONT, 9), anchor="w").pack(anchor="w")
        else:
            for i in range(3):
                num  = str(start + i).zfill(pad)
                name = f"🖼  {prefix}_{num}.png"
                tk.Label(self._preview_frame, text=name,
                         bg=t.SURFACE, fg=t.ACCENT,
                         font=(t.FONT, 9), anchor="w").pack(anchor="w", pady=1)

    def _start(self):
        if self._running:
            return
        folder = self._folder_var.get().strip()
        custom_annot = self._annot_var.get().strip()
        prefix = self._prefix_var.get().strip()

        if not folder:
            messagebox.showwarning("Dossier manquant", "Sélectionnez le dossier des images.")
            return
        if not prefix:
            messagebox.showwarning("Préfixe vide", "Veuillez entrer un préfixe.")
            return
        try:
            start = int(self._start_var.get())
            pad   = max(1, int(self._pad_var.get()))
        except ValueError:
            messagebox.showwarning("Valeur invalide",
                                   "Le numéro de départ et la largeur doivent être des entiers.")
            return

        mode_info = detect_annotation_mode(folder, custom_annot)
        mode = mode_info["mode"]
        n_img = mode_info["total_images"]
        n_ann = mode_info["count_with_annot"]

        if n_img == 0:
            messagebox.showwarning("Aucun fichier", "Aucun fichier image à renommer.")
            return

        # Message de confirmation précis
        if mode in ("same_folder", "separate_folder") and n_ann > 0:
            loc = "dans le même dossier" if mode == "same_folder" else "dans le dossier d'annotations"
            msg = (f"Voulez-vous renommer :\n"
                   f"  • {n_img} image(s)\n"
                   f"  • {n_ann} annotation(s) ({loc})\n\n"
                   f"Préfixe : {prefix}_{str(start).zfill(pad)}...\n\n"
                   f"Cette action est irréversible. Continuer ?")
        else:
            msg = (f"Voulez-vous renommer {n_img} image(s) (sans annotation) ?\n\n"
                   f"Préfixe : {prefix}_{str(start).zfill(pad)}...\n\n"
                   f"Cette action est irréversible. Continuer ?")

        if not messagebox.askyesno("Confirmation de renommage", msg):
            return

        self._running = True
        self._btn.set_state(False)
        self._progress.reset()
        if self._on_status:
            self._on_status("Renommage en cours…")

        threading.Thread(target=self._run,
                         args=(folder, prefix, start, pad, custom_annot),
                         daemon=True).start()

    def _run(self, folder, prefix, start, pad, custom_annot):
        def on_prog(cur, tot, name):
            self.after(0, self._progress.set_progress, cur, tot, f"{cur} / {tot} — {name}")

        result = rename_files(
            folder=folder,
            prefix=prefix,
            start=start,
            pad=pad,
            custom_annot_folder=custom_annot,
            progress_callback=on_prog,
        )
        self.after(0, self._done, result)

    def _done(self, result):
        self._running = False
        self._btn.set_state(True)

        r_img = result["renamed_images"]
        r_ann = result["renamed_annotations"]
        errs  = result["errors"]

        if self._on_status:
            self._on_status(f"Renommage terminé : {r_img} image(s), {r_ann} annotation(s)")

        if errs:
            details = "\n".join(errs[:10])
            messagebox.showerror("Erreurs de renommage",
                                 f"{r_img} image(s) et {r_ann} annotation(s) renommée(s).\n\nErreurs :\n{details}")
        else:
            if r_ann > 0:
                msg = f"✔  Renommage réussi !\n   • {r_img} image(s)\n   • {r_ann} annotation(s)"
            else:
                msg = f"✔  Renommage réussi !\n   • {r_img} image(s)"
            messagebox.showinfo("Renommage terminé", msg)

        self._progress.set_progress(r_img, r_img, f"Terminé — {r_img} image(s) · {r_ann} annotation(s)")
        self._refresh_all()
