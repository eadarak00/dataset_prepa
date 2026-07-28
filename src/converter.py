"""
converter.py — Conversion d'images multi-formats avec Pillow.
Formats supportés : BMP, PNG, JPEG, TIFF, WEBP
Supporte la séparation images/annotations dans des sous-dossiers dédiés.
"""
from __future__ import annotations
import shutil
from pathlib import Path
from PIL import Image

# Limite de pixels pour prévenir les attaques par bombe de décompression (DoS)
Image.MAX_IMAGE_PIXELS = 100_000_000

# Extensions reconnues comme images
IMAGE_EXTENSIONS = {".bmp", ".png", ".jpg", ".jpeg", ".tiff", ".tif", ".webp"}

# Extensions d'annotations reconnues
ANNOTATION_EXTENSIONS = (".xml", ".json", ".txt")

# Mapping format PIL
FORMAT_MAP = {
    "BMP":  "BMP",
    "PNG":  "PNG",
    "JPEG": "JPEG",
    "JPG":  "JPEG",
    "TIFF": "TIFF",
    "TIF":  "TIFF",
    "WEBP": "WEBP",
}

# Mapping extensions par format source
FORMAT_EXTENSIONS = {
    "BMP":  {".bmp"},
    "PNG":  {".png"},
    "JPEG": {".jpg", ".jpeg"},
    "TIFF": {".tiff", ".tif"},
    "WEBP": {".webp"},
}

# Extension de sortie principale par format
EXT_MAP = {
    "BMP":  ".bmp",
    "PNG":  ".png",
    "JPEG": ".jpg",
    "TIFF": ".tiff",
    "WEBP": ".webp",
}


def scan_images(folder: str, fmt_from: str = "") -> list[Path]:
    """Retourne la liste des images dans folder correspondant au format source."""
    folder_path = Path(folder)
    if not folder_path.is_dir():
        return []

    fmt_clean = fmt_from.upper().strip()
    valid_exts = FORMAT_EXTENSIONS.get(fmt_clean, set())

    result = []
    for f in sorted(folder_path.rglob("*")):
        if f.suffix.lower() in IMAGE_EXTENSIONS:
            if not valid_exts or f.suffix.lower() in valid_exts:
                result.append(f)
    return result


def check_colocated(folder: str, fmt_from: str = "") -> dict:
    """
    Vérifie que les annotations sont bien co-localisées avec les images.
    """
    images = scan_images(folder, fmt_from)
    with_annot  = 0
    without_ann = []
    ann_types: set[str] = set()

    for fp in images:
        found = False
        for ext in ANNOTATION_EXTENSIONS:
            ann = fp.with_suffix(ext)
            if ann.exists():
                found = True
                ann_types.add(ext)
        if found:
            with_annot += 1
        else:
            without_ann.append(fp.name)

    return {
        "total":         len(images),
        "with_annot":    with_annot,
        "without_annot": without_ann,
        "ann_types":     ann_types,
    }


def convert_folder(
    src_dir: str,
    dst_dir: str,
    fmt_from: str,
    fmt_to: str,
    keep_annotations: bool = True,
    separate_annotations: bool = False,
    progress_callback=None,  # (current, total, filename)
) -> dict:
    """
    Convertit toutes les images de src_dir (filtrées par fmt_from) vers dst_dir dans le format fmt_to.
    Si src_dir == dst_dir, les anciennes images d'origine (extensions différentes) sont nettoyées.
    """
    src_path = Path(src_dir)
    dst_path = Path(dst_dir)

    if not src_path.is_dir():
        return {"converted": 0, "skipped": 0,
                "errors": [f"Dossier source introuvable : {src_dir}"]}

    dst_path.mkdir(parents=True, exist_ok=True)

    is_same_dir = src_path.resolve() == dst_path.resolve()

    pil_fmt = FORMAT_MAP.get(fmt_to.upper(), "PNG")
    ext_out = EXT_MAP.get(fmt_to.upper(), ".png")

    files = scan_images(src_dir, fmt_from)
    total = len(files)
    if total == 0:
        filter_msg = f" '{fmt_from}'" if fmt_from and "TOUS" not in fmt_from.upper() else ""
        return {"converted": 0, "skipped": 0,
                "errors": [f"Aucune image{filter_msg} trouvée dans {src_dir}"]}

    converted   = 0
    skipped     = 0
    annotations = 0
    errors      = []

    # Sous-dossiers de séparation (créés uniquement si l'option est active)
    img_dir = dst_path / "images"       if separate_annotations else dst_path
    ann_dir = dst_path / "annotations"  if separate_annotations else None

    for idx, fp in enumerate(files, start=1):
        try:
            # ── Chemin image de sortie ────────────────────────────────────────
            try:
                rel = fp.relative_to(src_path)
            except ValueError:
                rel = Path(fp.name)

            out_file = img_dir / rel.with_suffix(ext_out)
            out_file.parent.mkdir(parents=True, exist_ok=True)

            # ── Conversion d'image avec Pillow ────────────────────────────────
            with Image.open(fp) as img:
                # Gérer la transparence pour JPEG et BMP (fond blanc au lieu de noir)
                if pil_fmt in ("JPEG", "BMP") and img.mode in ("RGBA", "P", "LA"):
                    bg = Image.new("RGB", img.size, (255, 255, 255))
                    if img.mode in ("RGBA", "LA"):
                        bg.paste(img, mask=img.split()[-1])
                    else:
                        bg.paste(img.convert("RGB"))
                    save_img = bg
                elif pil_fmt == "JPEG" and img.mode != "RGB":
                    save_img = img.convert("RGB")
                else:
                    save_img = img

                save_img.save(out_file, format=pil_fmt)

            # Si conversion sur place et changement d'extension : supprimer l'ancien fichier uniquement si la conversion a réussi
            if is_same_dir and not separate_annotations and fp.resolve() != out_file.resolve():
                if out_file.exists() and out_file.stat().st_size > 0:
                    if fp.exists():
                        fp.unlink()

            # ── Annotations ───────────────────────────────────────────────────
            if keep_annotations:
                for ann_ext in ANNOTATION_EXTENSIONS:
                    ann_src = fp.with_suffix(ann_ext)
                    if ann_src.exists():
                        if separate_annotations:
                            ann_dst = ann_dir / rel.with_suffix(ann_ext)
                            ann_dst.parent.mkdir(parents=True, exist_ok=True)
                            if is_same_dir and ann_src.resolve() != ann_dst.resolve():
                                shutil.move(str(ann_src), str(ann_dst))
                            else:
                                ann_dst.write_bytes(ann_src.read_bytes())
                        else:
                            ann_dst = out_file.with_suffix(ann_ext)
                            if ann_src.resolve() != ann_dst.resolve():
                                ann_dst.write_bytes(ann_src.read_bytes())
                        annotations += 1

            converted += 1

        except Exception as exc:
            errors.append(f"{fp.name} : {exc}")
            skipped += 1

        if progress_callback:
            progress_callback(idx, total, fp.name)

    return {
        "converted":   converted,
        "skipped":     skipped,
        "annotations": annotations,
        "errors":      errors,
    }
