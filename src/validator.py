"""
validator.py — Validation de l'intégrité d'un dataset.
"""
from __future__ import annotations
import hashlib
from pathlib import Path
from PIL import Image, UnidentifiedImageError

# Limite de pixels pour prévenir les attaques par bombe de décompression (DoS)
Image.MAX_IMAGE_PIXELS = 100_000_000


def _file_md5(file_path: Path) -> str:
    """Calcule le MD5 par blocs de 64 KB pour éviter de tout charger en RAM."""
    hasher = hashlib.md5()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            hasher.update(chunk)
    return hasher.hexdigest()

IMAGE_EXTENSIONS = {".bmp", ".png", ".jpg", ".jpeg", ".tiff", ".tif", ".webp"}
ANNOTATION_EXTENSIONS = {".xml", ".json", ".txt"}


def validate_dataset(
    folder: str,
    check_formats:     bool = True,
    check_corrupt:     bool = True,
    check_annotations: bool = True,
    check_duplicates:  bool = True,
    check_empty_dirs:  bool = True,
    progress_callback=None,  # (current, total, filename)
) -> dict:
    """
    Analyse le dataset et retourne un rapport complet.

    Retourne :
    {
        "total_images"    : int,
        "formats"         : dict[str, int],   # ext → count
        "corrupt"         : list[str],
        "missing_annots"  : list[str],
        "duplicates"      : list[list[str]],  # groupes de doublons
        "empty_dirs"      : list[str],
        "warnings"        : int,
        "errors"          : list[str],
    }
    """
    folder_path = Path(folder)
    if not folder_path.is_dir():
        return {
            "total_images": 0, "formats": {}, "corrupt": [],
            "missing_annots": [], "duplicates": [], "empty_dirs": [],
            "warnings": 0,
            "errors": [f"Dossier introuvable : {folder}"],
        }

    all_images = sorted([
        f for f in folder_path.rglob("*")
        if f.is_file() and f.suffix.lower() in IMAGE_EXTENSIONS
    ])
    total = len(all_images)

    formats:       dict[str, int]   = {}
    corrupt:       list[str]        = []
    missing_annots: list[str]       = []
    hash_map:      dict[str, list[str]] = {}
    duplicates:    list[list[str]]  = []
    errors:        list[str]        = []

    for idx, f in enumerate(all_images, start=1):
        # ── Formats ───────────────────────────────────────────────────────────
        if check_formats:
            ext = f.suffix.lower().lstrip(".")
            formats[ext] = formats.get(ext, 0) + 1

        # ── Fichiers corrompus ────────────────────────────────────────────────
        if check_corrupt:
            try:
                with Image.open(f) as img:
                    img.verify()
            except (UnidentifiedImageError, Exception):
                corrupt.append(str(f.relative_to(folder_path)))

        # ── Annotations manquantes ────────────────────────────────────────────
        if check_annotations:
            has_ann = any(f.with_suffix(e).exists() for e in ANNOTATION_EXTENSIONS)
            if not has_ann:
                missing_annots.append(str(f.relative_to(folder_path)))

        # ── Doublons (hash MD5 par blocs) ──────────────────────────────────────
        if check_duplicates:
            try:
                h = _file_md5(f)
                rel_p = str(f.relative_to(folder_path)) if f.is_relative_to(folder_path) else f.name
                hash_map.setdefault(h, []).append(rel_p)
            except Exception as exc:
                errors.append(f"Hachage impossible pour {f.name} : {exc}")

        if progress_callback:
            progress_callback(idx, total, f.name)

    # Groupes de doublons
    if check_duplicates:
        duplicates = [paths for paths in hash_map.values() if len(paths) > 1]

    # ── Dossiers vides ────────────────────────────────────────────────────────
    empty_dirs: list[str] = []
    if check_empty_dirs:
        for d in sorted(folder_path.rglob("*")):
            if d.is_dir() and not any(d.iterdir()):
                empty_dirs.append(str(d.relative_to(folder_path)))

    warnings = len(corrupt) + len(missing_annots) + len(duplicates) + len(empty_dirs)

    return {
        "total_images":  total,
        "formats":       formats,
        "corrupt":       corrupt,
        "missing_annots": missing_annots,
        "duplicates":    duplicates,
        "empty_dirs":    empty_dirs,
        "warnings":      warnings,
        "errors":        errors,
    }
