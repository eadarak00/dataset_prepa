"""
widgets.py — Composants réutilisables de l'interface.
Dataset Preparation Tool.
"""
from __future__ import annotations
import tkinter as tk
from tkinter import ttk, filedialog, simpledialog, messagebox
from pathlib import Path
from . import theme as t

try:
    from tkinterdnd2 import DND_FILES
    HAS_DND = True
except ImportError:
    HAS_DND = False


# ─────────────────────────────────────────────────────────────────────────────
#  Tooltip — Info-bulle au survol du curseur
# ─────────────────────────────────────────────────────────────────────────────
class Tooltip:
    """Info-bulle moderne s'affichant lors du survol de la souris sur un widget."""

    def __init__(self, widget, text: str):
        self.widget = widget
        self.text = text
        self.tip_window = None
        if text:
            self.widget.bind("<Enter>", self.show_tip, add="+")
            self.widget.bind("<Leave>", self.hide_tip, add="+")

    def show_tip(self, event=None):
        if self.tip_window or not self.text:
            return
        try:
            x = self.widget.winfo_rootx() + 20
            y = self.widget.winfo_rooty() + self.widget.winfo_height() + 5
            self.tip_window = tw = tk.Toplevel(self.widget)
            tw.wm_overrideredirect(True)
            tw.wm_geometry(f"+{x}+{y}")
            label = tk.Label(tw, text=self.text, justify="left",
                             bg=t.SURFACE3, fg=t.TEXT, relief="solid", bd=1,
                             font=(t.FONT, 9), padx=8, pady=4)
            label.pack(ipadx=1)
        except Exception:
            pass

    def hide_tip(self, event=None):
        tw = self.tip_window
        self.tip_window = None
        if tw:
            try:
                tw.destroy()
            except Exception:
                pass


def setup_folder_dnd(widget, var: tk.StringVar):
    """Enregistre le widget pour accepter le Glisser-Déposer (Drag & Drop) de dossiers."""
    if not HAS_DND:
        return

    def on_drop(event):
        data = event.data.strip()
        if data.startswith("{") and data.endswith("}"):
            data = data[1:-1]
        elif " " in data and not Path(data).exists():
            parts = data.split()
            if parts:
                data = parts[0].strip("{}")

        path = Path(data)
        if path.is_file():
            path = path.parent
        if path.is_dir():
            var.set(str(path))

    try:
        widget.drop_target_register(DND_FILES)
        widget.dnd_bind("<<Drop>>", on_drop)
    except Exception:
        pass


def create_new_folder_dialog(parent_window, var: tk.StringVar):
    """
    Ouvre une boîte de dialogue pour créer un nouveau dossier propre et sélectionne son chemin.
    """
    current = var.get().strip()
    if current and Path(current).parent.is_dir():
        initial_dir = str(Path(current).parent)
    elif current and Path(current).is_dir():
        initial_dir = current
    else:
        initial_dir = str(Path.home())

    parent_path = filedialog.askdirectory(
        title="Sélectionnez le répertoire parent où créer le nouveau dossier",
        initialdir=initial_dir
    )
    if not parent_path:
        return

    folder_name = simpledialog.askstring(
        "Nouveau dossier",
        "Entrez le nom du nouveau dossier à créer :",
        parent=parent_window
    )
    if not folder_name or not folder_name.strip():
        return

    folder_name = folder_name.strip()
    new_dir = Path(parent_path) / folder_name
    try:
        new_dir.mkdir(parents=True, exist_ok=True)
        var.set(str(new_dir))
        messagebox.showinfo("Dossier créé", f"✔ Dossier créé avec succès :\n{new_dir}")
    except Exception as exc:
        messagebox.showerror("Erreur de création", f"Impossible de créer le dossier :\n{exc}")


def _adjust(hex_color: str, f: float) -> str:
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i+2], 16) for i in (0, 2, 4))
    return (f"#{max(0,min(255,int(r+255*f))):02x}"
            f"{max(0,min(255,int(g+255*f))):02x}"
            f"{max(0,min(255,int(b+255*f))):02x}")


# ─────────────────────────────────────────────────────────────────────────────
#  FlatButton
# ─────────────────────────────────────────────────────────────────────────────
class FlatButton(tk.Frame):
    """Bouton plat stylé avec survol, icône optionnelle et état désactivable."""

    def __init__(self, parent, text="", image=None, command=None,
                 bg=t.ACCENT, fg=t.SURFACE, padx=16, pady=8, tooltip="", **kw):
        super().__init__(parent, bg=bg, cursor="hand2", **kw)
        self._bg_orig  = bg
        self._bg_hover = _adjust(bg, 0.12)
        self._cmd      = command
        self._orig_cmd = command
        self._enabled  = True

        self.inner = tk.Frame(self, bg=bg)
        self.inner.pack(padx=padx, pady=pady)

        if image:
            self._lbl_img = tk.Label(self.inner, image=image, bg=bg)
            self._lbl_img.pack(side="left", padx=(0, 6) if text else 0)
        else:
            self._lbl_img = None

        self._lbl_txt = tk.Label(self.inner, text=text, bg=bg, fg=fg,
                                 font=t.F_BASE_B)
        if text:
            self._lbl_txt.pack(side="left")

        for w in (self, self.inner, self._lbl_txt) + ((self._lbl_img,) if self._lbl_img else ()):
            w.bind("<Enter>", self._on_enter)
            w.bind("<Leave>", self._on_leave)
            w.bind("<Button-1>", self._on_click)

        if tooltip:
            Tooltip(self, tooltip)

    def _on_enter(self, _):
        if self._enabled:
            self._set_bg(self._bg_hover)

    def _on_leave(self, _):
        if self._enabled:
            self._set_bg(self._bg_orig)

    def _on_click(self, _):
        if self._enabled and self._cmd:
            self._cmd()

    def _set_bg(self, color):
        self.config(bg=color)
        self.inner.config(bg=color)
        self._lbl_txt.config(bg=color)
        if self._lbl_img:
            self._lbl_img.config(bg=color)

    def set_state(self, enabled: bool):
        self._enabled = enabled
        if enabled:
            self._cmd = self._orig_cmd
            self.config(cursor="hand2")
            self._set_bg(self._bg_orig)
            self._lbl_txt.config(fg=t.SURFACE if self._bg_orig == t.ACCENT else t.TEXT)
        else:
            self.config(cursor="")
            self._set_bg(t.SURFACE3)
            self._lbl_txt.config(fg=t.TEXT_MUTED)

    def config_text(self, text: str):
        self._lbl_txt.config(text=text)


# ─────────────────────────────────────────────────────────────────────────────
#  HRule / VRule
# ─────────────────────────────────────────────────────────────────────────────
class HRule(tk.Frame):
    """Séparateur horizontal 1 px."""
    def __init__(self, parent, **kw):
        super().__init__(parent, bg=t.BORDER, height=1, **kw)


class VRule(tk.Frame):
    """Séparateur vertical 1 px."""
    def __init__(self, parent, **kw):
        super().__init__(parent, bg=t.BORDER, width=1, **kw)


# ─────────────────────────────────────────────────────────────────────────────
#  FieldRow
# ─────────────────────────────────────────────────────────────────────────────
class FieldRow(tk.Frame):
    """Rangée label (gauche) + widget (droite) sur fond SURFACE."""

    def __init__(self, parent, label: str, bg=t.SURFACE, tooltip="", **kw):
        super().__init__(parent, bg=bg, **kw)
        lbl = tk.Label(self, text=label, bg=bg, fg=t.TEXT_SUB,
                       font=t.F_BASE, anchor="w", width=14)
        lbl.pack(side="left")
        if tooltip:
            Tooltip(lbl, tooltip)


# ─────────────────────────────────────────────────────────────────────────────
#  EntryField
# ─────────────────────────────────────────────────────────────────────────────
def make_entry(parent, textvariable=None, width=30, tooltip="", enable_dnd=True, **kw) -> tk.Entry:
    """Crée un Entry stylé avec support optionnel d'info-bulle et de Glisser-Déposer (Drag & Drop)."""
    e = tk.Entry(parent, textvariable=textvariable, width=width,
                 bg=t.SURFACE2, fg=t.TEXT, insertbackground=t.TEXT,
                 relief="flat", font=t.F_BASE, bd=0,
                 highlightthickness=1,
                 highlightcolor=t.ACCENT,
                 highlightbackground=t.BORDER, **kw)
    if tooltip:
        Tooltip(e, tooltip)
    if enable_dnd and textvariable:
        setup_folder_dnd(e, textvariable)
    return e


# ─────────────────────────────────────────────────────────────────────────────
#  Checkbox
# ─────────────────────────────────────────────────────────────────────────────
class CheckOption(tk.Frame):
    """Checkbox + label sur fond bg avec gestion d'activation/désactivation et info-bulle."""

    def __init__(self, parent, text: str, value=True, tooltip="",
                 bg=t.SURFACE, **kw):
        super().__init__(parent, bg=bg, **kw)
        self._bg = bg
        self._var = tk.BooleanVar(value=value)
        self._cb = tk.Checkbutton(self, text=text, variable=self._var,
                                  bg=bg, fg=t.TEXT_SUB, font=t.F_BASE,
                                  activebackground=bg, activeforeground=t.TEXT,
                                  disabledforeground=t.TEXT_MUTED,
                                  selectcolor=t.SURFACE2,
                                  highlightthickness=0, bd=0,
                                  cursor="hand2")
        self._cb.pack(anchor="w")
        if tooltip:
            Tooltip(self._cb, tooltip)

    @property
    def value(self) -> bool:
        return self._var.get()

    @value.setter
    def value(self, val: bool):
        self._var.set(val)

    def set_enabled(self, enabled: bool):
        """Active ou désactive la case à cocher."""
        if enabled:
            self._cb.config(state="normal", cursor="hand2", fg=t.TEXT_SUB)
        else:
            self._var.set(False)
            self._cb.config(state="disabled", cursor="", fg=t.TEXT_MUTED)

    def trace_add(self, callback):
        """S'abonne aux modifications de l'état de la case."""
        return self._var.trace_add("write", lambda *_: callback(self._var.get()))


# ─────────────────────────────────────────────────────────────────────────────
#  GroupBox
# ─────────────────────────────────────────────────────────────────────────────
class GroupBox(tk.Frame):
    """Cadre de groupe avec titre optionnel."""

    def __init__(self, parent, title="", padx=16, pady=12,
                 bg=t.SURFACE, tooltip="", **kw):
        super().__init__(parent, bg=bg, **kw)
        self._bg = bg
        self.body = tk.Frame(self, bg=bg)
        if title:
            lbl = tk.Label(self, text=title, bg=bg, fg=t.TEXT,
                           font=t.F_MD_B, anchor="w")
            lbl.pack(anchor="w", padx=padx, pady=(pady, 4))
            if tooltip:
                Tooltip(lbl, tooltip)
            HRule(self).pack(fill="x", padx=padx)
        self.body.pack(fill="both", expand=True, padx=padx, pady=pady)


# ─────────────────────────────────────────────────────────────────────────────
#  ProgressSection
# ─────────────────────────────────────────────────────────────────────────────
class ProgressSection(tk.Frame):
    """Barre de progression + label de statut."""

    def __init__(self, parent, bg=t.SURFACE, **kw):
        super().__init__(parent, bg=bg, **kw)
        self._pbar = ttk.Progressbar(self, orient="horizontal",
                                     mode="determinate",
                                     style="App.Horizontal.TProgressbar")
        self._pbar.pack(fill="x", pady=(0, 6))
        self._lbl = tk.Label(self, text="", bg=bg, fg=t.TEXT_MUTED,
                             font=t.F_BASE)
        self._lbl.pack(anchor="w")

    def reset(self):
        self._pbar["value"] = 0
        self._lbl.config(text="")

    def set_progress(self, current: int, total: int, message: str = ""):
        pct = (current / total * 100) if total > 0 else 0
        self._pbar["value"] = pct
        self._lbl.config(text=message or f"{current} / {total} ({pct:.0f}%)")

    def set_message(self, message: str):
        self._lbl.config(text=message)


# ─────────────────────────────────────────────────────────────────────────────
#  ScrollableFrame
# ─────────────────────────────────────────────────────────────────────────────
class ScrollableFrame(tk.Frame):
    """Cadre avec défilement vertical automatique via canvas."""

    def __init__(self, parent, bg=t.BG, **kw):
        super().__init__(parent, bg=bg, **kw)
        self.canvas = tk.Canvas(self, bg=bg, bd=0, highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.inner = tk.Frame(self.canvas, bg=bg)

        self.inner_id = self.canvas.create_window((0, 0), window=self.inner, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        self.inner.bind("<Configure>", self._on_frame_configure)
        self.canvas.bind("<Configure>", self._on_canvas_configure)
        self.bind_all("<MouseWheel>", self._on_mousewheel)
        self.bind_all("<Button-4>", self._on_mousewheel)
        self.bind_all("<Button-5>", self._on_mousewheel)

    def _on_frame_configure(self, _=None):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _on_canvas_configure(self, event):
        self.canvas.itemconfig(self.inner_id, width=event.width)

    def _on_mousewheel(self, event):
        if event.num == 4:
            self.canvas.yview_scroll(-1, "units")
        elif event.num == 5:
            self.canvas.yview_scroll(1, "units")
        elif event.delta:
            self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
