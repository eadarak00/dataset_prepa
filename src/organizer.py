"""
organizer.py — Organisation d'un dataset selon différentes stratégies.
"""
from __future__ import annotations
import shutil
from pathlib import Path
from datetime import datetime

IMAGE_EXTENSIONS = {".bmp", ".png", ".jpg", ".jpeg", ".tiff", ".tif", ".webp"}


def _all_images(folder: Path) -> list[Path]:
    return sorted([f for f in folder.rglob("*")
                   if f.is_file() and f.suffix.lower() in IMAGE_EXTENSIONS])


def _copy_or_move(src: Path, dst_dir: Path, copy: bool):
    dst_dir.mkdir(parents=True, exist_ok=True)
    dst = dst_dir / src.name
    # Évite l'écrasement silencieux
    if dst.exists() and dst != src:
        stem = dst.stem
        suffix = dst.suffix
        i = 1
        while dst.exists():
            dst = dst_dir / f"{stem}_{i}{suffix}"
            i += 1
    if copy:
        shutil.copy2(src, dst)
    else:
        shutil.move(str(src), str(dst))
    return dst


def organize_dataset(
    src_dir: str,
    dst_dir: str,
    strategy: str = "par_classe",   # "par_classe" | "par_format" | "par_date" | "plat"
    copy_files: bool = True,
    move_annotations: bool = True,
    flatten: bool = False,
    progress_callback=None,  # (current, total, filename)
) -> dict:
    """
    Organise les images de src_dir vers dst_dir selon la stratégie choisie.

    Retourne : {"moved": int, "errors": list[str]}
    """
    src_path = Path(src_dir)
    dst_path = Path(dst_dir)

    if not src_path.is_dir():
        return {"moved": 0, "errors": [f"Dossier source introuvable : {src_dir}"]}

    files = _all_images(src_path)
    total = len(files)
    if total == 0:
        return {"moved": 0, "errors": ["Aucune image trouvée."]}

    errors: list[str] = []
    moved = 0

    for idx, f in enumerate(files, start=1):
        try:
            # Calcul du sous-dossier de destination
            if strategy == "par_classe":
                if flatten:
                    sub = dst_path
                else:
                    # Classe = premier niveau sous src
                    try:
                        rel = f.relative_to(src_path)
                        cls = rel.parts[0] if len(rel.parts) > 1 else "divers"
                    except ValueError:
                        cls = "divers"
                    sub = dst_path / cls

            elif strategy == "par_format":
                ext = f.suffix.lower().lstrip(".")
                sub = dst_path / ext

            elif strategy == "par_date":
                mtime = datetime.fromtimestamp(f.stat().st_mtime)
                sub = dst_path / f"{mtime.year}-{mtime.month:02d}"

            else:  # plat
                sub = dst_path

            out = _copy_or_move(f, sub, copy=copy_files)
            moved += 1

            # Annotations associées
            if move_annotations:
                for ann_ext in (".xml", ".json", ".txt"):
                    ann = f.with_suffix(ann_ext)
                    if ann.exists():
                        _copy_or_move(ann, sub, copy=copy_files)

        except Exception as exc:
            errors.append(f"{f.name} : {exc}")

        if progress_callback:
            progress_callback(idx, total, f.name)

    return {"moved": moved, "errors": errors}
