"""
renamer.py — Renommage en masse d'images et d'annotations avec numérotation.

Modes supportés :
  1. Annotations dans le même dossier que les images (auto-détecté)
  2. Annotations dans un dossier séparé (sélectionné par l'utilisateur)
  3. Images seules sans annotations
"""
from __future__ import annotations
import os
from pathlib import Path

IMAGE_EXTENSIONS = {".bmp", ".png", ".jpg", ".jpeg", ".tiff", ".tif", ".webp"}
ANNOTATION_EXTENSIONS = {".xml", ".json", ".txt"}


def list_files(folder: str, extensions: set[str] | None = None) -> list[Path]:
    """Liste les fichiers dans folder (tri naturel)."""
    folder_path = Path(folder)
    if not folder_path.is_dir():
        return []
    exts = extensions or IMAGE_EXTENSIONS
    return sorted([f for f in folder_path.iterdir()
                   if f.is_file() and f.suffix.lower() in exts])


def detect_annotation_mode(image_folder: str, custom_annot_folder: str = "") -> dict:
    """
    Détecte où se trouvent les annotations par rapport aux images.

    Retourne :
    {
        "mode": "same_folder" | "separate_folder" | "none",
        "annot_dir": Path | None,
        "count_with_annot": int,
        "total_images": int,
        "ann_types": set[str],
    }
    """
    img_dir = Path(image_folder)
    if not img_dir.is_dir():
        return {"mode": "none", "annot_dir": None, "count_with_annot": 0, "total_images": 0, "ann_types": set()}

    images = list_files(image_folder)
    total = len(images)
    if total == 0:
        return {"mode": "none", "annot_dir": None, "count_with_annot": 0, "total_images": 0, "ann_types": set()}

    # 1. Tester d'abord si dossier d'annotations séparé spécifié
    if custom_annot_folder and custom_annot_folder.strip():
        annot_path = Path(custom_annot_folder.strip())
        if annot_path.is_dir():
            count = 0
            types = set()
            for img in images:
                for ext in ANNOTATION_EXTENSIONS:
                    ann = annot_path / (img.stem + ext)
                    if ann.exists():
                        count += 1
                        types.add(ext)
                        break
            return {
                "mode": "separate_folder",
                "annot_dir": annot_path,
                "count_with_annot": count,
                "total_images": total,
                "ann_types": types,
            }

    # 2. Sinon, tester si les annotations sont dans le même dossier
    count = 0
    types = set()
    for img in images:
        for ext in ANNOTATION_EXTENSIONS:
            ann = img.with_suffix(ext)
            if ann.exists():
                count += 1
                types.add(ext)
                break

    if count > 0:
        return {
            "mode": "same_folder",
            "annot_dir": img_dir,
            "count_with_annot": count,
            "total_images": total,
            "ann_types": types,
        }

    # 3. Aucune annotation trouvée
    return {
        "mode": "none",
        "annot_dir": None,
        "count_with_annot": 0,
        "total_images": total,
        "ann_types": set(),
    }


import uuid


def _sanitize_prefix(prefix: str) -> str:
    """Nettoie le préfixe pour empêcher toute traversée de répertoire (Path Traversal)."""
    clean = Path(prefix).name
    clean = "".join(c for c in clean if c.isalnum() or c in ("-", "_"))
    return clean


def preview_rename(
    folder: str,
    prefix: str,
    start: int = 1,
    pad: int = 3,
    count: int = 5,
    custom_annot_folder: str = "",
) -> list[dict]:
    """
    Retourne une liste de dicts pour l'aperçu :
    [
        {"old_img": "a.png", "new_img": "pref_001.png",
         "old_ann": "a.xml", "new_ann": "pref_001.xml"}, ...
    ]
    """
    img_dir = Path(folder)
    if not img_dir.is_dir():
        return []

    clean_prefix = _sanitize_prefix(prefix) or "image"

    mode_info = detect_annotation_mode(folder, custom_annot_folder)
    mode = mode_info["mode"]
    annot_dir = mode_info["annot_dir"]

    images = list_files(folder)[:count]
    result = []

    for i, img in enumerate(images):
        num = str(start + i).zfill(pad)
        new_img_name = f"{clean_prefix}_{num}{img.suffix.lower()}"

        ann_old_name = None
        ann_new_name = None

        if mode == "same_folder" and annot_dir:
            for ext in ANNOTATION_EXTENSIONS:
                ann = img.with_suffix(ext)
                if ann.exists():
                    ann_old_name = ann.name
                    ann_new_name = f"{clean_prefix}_{num}{ext}"
                    break
        elif mode == "separate_folder" and annot_dir:
            for ext in ANNOTATION_EXTENSIONS:
                ann = annot_dir / (img.stem + ext)
                if ann.exists():
                    ann_old_name = ann.name
                    ann_new_name = f"{clean_prefix}_{num}{ext}"
                    break

        result.append({
            "old_img": img.name,
            "new_img": new_img_name,
            "old_ann": ann_old_name,
            "new_ann": ann_new_name,
        })

    return result


def rename_files(
    folder: str,
    prefix: str,
    start: int = 1,
    pad: int = 3,
    custom_annot_folder: str = "",
    progress_callback=None,  # (current, total, filename)
) -> dict:
    """
    Renomme les fichiers images et leurs annotations associées.

    - Si les annotations sont dans le même dossier : renomme les 2.
    - Si un dossier séparé d'annotations est donné : renomme les 2 dans leurs dossiers respectifs.
    - Si pas d'annotation : renomme seulement les images.

    Retourne : {"renamed_images": int, "renamed_annotations": int, "mode": str, "errors": list[str]}
    """
    img_dir = Path(folder)
    if not img_dir.is_dir():
        return {"renamed_images": 0, "renamed_annotations": 0, "mode": "none",
                "errors": [f"Dossier introuvable : {folder}"]}

    clean_prefix = _sanitize_prefix(prefix)
    if not clean_prefix:
        return {"renamed_images": 0, "renamed_annotations": 0, "mode": "none",
                "errors": ["Le préfixe est invalide ou contient des caractères interdits."]}

    mode_info = detect_annotation_mode(folder, custom_annot_folder)
    mode = mode_info["mode"]
    annot_dir = mode_info["annot_dir"]

    images = list_files(folder)
    total = len(images)
    if total == 0:
        return {"renamed_images": 0, "renamed_annotations": 0, "mode": mode,
                "errors": ["Aucun fichier image trouvé dans le dossier."]}

    errors: list[str] = []
    renamed_images = 0
    renamed_annotations = 0

    # Étape 1 : Construire la liste des objets à renommer
    pairs: list[tuple[Path, Path | None]] = []
    for img in images:
        ann_file = None
        if mode == "same_folder" and annot_dir:
            for ext in ANNOTATION_EXTENSIONS:
                candidate = img.with_suffix(ext)
                if candidate.exists():
                    ann_file = candidate
                    break
        elif mode == "separate_folder" and annot_dir:
            for ext in ANNOTATION_EXTENSIONS:
                candidate = annot_dir / (img.stem + ext)
                if candidate.exists():
                    ann_file = candidate
                    break
        pairs.append((img, ann_file))

    # Étape 2 : Passe 1 — Noms temporaires uniques (UUID) pour éviter toute collision
    tmp_items: list[tuple[Path, Path, Path | None, Path | None]] = []
    # (tmp_img, orig_img, tmp_ann, orig_ann)

    phase1_failed = False
    for i, (img, ann) in enumerate(pairs):
        unique_id = uuid.uuid4().hex[:12]
        tmp_img = img.parent / f".tmp_{unique_id}_{i}{img.suffix.lower()}"
        tmp_ann = None
        try:
            img.rename(tmp_img)
            if ann and ann.exists():
                tmp_ann = ann.parent / f".tmp_{unique_id}_{i}{ann.suffix.lower()}"
                ann.rename(tmp_ann)
            tmp_items.append((tmp_img, img, tmp_ann, ann))
        except Exception as exc:
            errors.append(f"Impossible de préparer le renommage de {img.name} : {exc}")
            phase1_failed = True
            break

    # Si la passe 1 a échoué, restauration immédiate de tous les fichiers temporaires
    if phase1_failed:
        for tmp_img, orig_img, tmp_ann, orig_ann in reversed(tmp_items):
            try:
                if tmp_img.exists():
                    tmp_img.rename(orig_img)
                if tmp_ann and tmp_ann.exists() and orig_ann:
                    tmp_ann.rename(orig_ann)
            except Exception:
                pass
        return {
            "renamed_images": 0,
            "renamed_annotations": 0,
            "mode": mode,
            "errors": errors,
        }

    # Étape 3 : Passe 2 — Noms finaux
    for i, (tmp_img, orig_img, tmp_ann, orig_ann) in enumerate(tmp_items):
        num = str(start + i).zfill(pad)
        new_img_name = f"{clean_prefix}_{num}{tmp_img.suffix.lower()}"
        new_img_path = tmp_img.parent / new_img_name

        try:
            tmp_img.rename(new_img_path)
            renamed_images += 1

            if tmp_ann and orig_ann:
                new_ann_name = f"{clean_prefix}_{num}{tmp_ann.suffix.lower()}"
                new_ann_path = tmp_ann.parent / new_ann_name
                tmp_ann.rename(new_ann_path)
                renamed_annotations += 1

        except Exception as exc:
            # Tente restauration de cet élément
            try:
                if tmp_img.exists():
                    tmp_img.rename(orig_img)
                if tmp_ann and tmp_ann.exists() and orig_ann:
                    tmp_ann.rename(orig_ann)
            except Exception:
                pass
            errors.append(f"{orig_img.name} → {new_img_name} : {exc}")

        if progress_callback:
            progress_callback(i + 1, len(tmp_items), new_img_name)

    return {
        "renamed_images": renamed_images,
        "renamed_annotations": renamed_annotations,
        "mode": mode,
        "errors": errors,
    }

