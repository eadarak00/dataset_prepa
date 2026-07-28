"""
splitter.py — Séparation d'un dataset en train / val / test avec synchronisation des annotations.
"""
from __future__ import annotations
import random
import shutil
from pathlib import Path
from collections import defaultdict

IMAGE_EXTENSIONS = {".bmp", ".png", ".jpg", ".jpeg", ".tiff", ".tif", ".webp"}
def _safe_copy(src: Path, dst_dir: Path) -> Path:
    """Copie un fichier vers dst_dir en évitant tout écrasement silencieux."""
    dst_dir.mkdir(parents=True, exist_ok=True)
    dst = dst_dir / src.name
    if dst.exists() and dst.resolve() != src.resolve():
        stem = dst.stem
        suffix = dst.suffix
        i = 1
        while dst.exists():
            dst = dst_dir / f"{stem}_{i}{suffix}"
            i += 1
    shutil.copy2(src, dst)
    return dst


def _gather_files(folder: Path) -> list[Path]:
    """Collecte toutes les images (tri stable)."""
    return sorted([f for f in folder.rglob("*") if f.suffix.lower() in IMAGE_EXTENSIONS])


def _gather_by_class(folder: Path) -> dict[str, list[Path]]:
    """Groupe les images par sous-dossier (classe)."""
    by_class: dict[str, list[Path]] = defaultdict(list)
    for f in _gather_files(folder):
        cls = f.parent.name
        # Si l'image est directement à la racine, classe vide
        if f.parent == folder:
            by_class[""].append(f)
        else:
            by_class[cls].append(f)
    return dict(by_class)


def split_dataset(
    src_dir: str,
    dst_dir: str,
    train_pct: int = 70,
    val_pct:   int = 20,
    test_pct:  int = 10,
    shuffle:   bool = True,
    preserve_classes: bool = True,
    separate_subfolders: bool = True,
    custom_annot_folder: str = "",
    progress_callback=None,  # (current, total, filename)
) -> dict:
    """
    Copie les images et leurs annotations dans dst_dir/train, dst_dir/val, dst_dir/test.

    - Si separate_subfolders=True : crée des sous-dossiers images/ et labels/ dans chaque split.
    - Si val_pct ou test_pct vaut 0 (ou a 0 fichier), aucun sous-dossier vide n'est créé.
    - Si les annotations sont côte-à-côte avec les images : elles sont copiées dans le même split.
    - Si un dossier d'annotations séparé est donné : l'annotation correspondante est copiée avec l'image dans le split.

    Retourne : {"train": int, "val": int, "test": int, "annotations": int, "errors": list[str]}
    """
    src_path = Path(src_dir)
    dst_path = Path(dst_dir)

    if not src_path.is_dir():
        return {"train": 0, "val": 0, "test": 0, "annotations": 0,
                "errors": [f"Dossier source introuvable : {src_dir}"]}

    total_pct = train_pct + val_pct + test_pct
    if total_pct != 100:
        return {"train": 0, "val": 0, "test": 0, "annotations": 0,
                "errors": [f"La somme des pourcentages est {total_pct}% (doit être exactement 100%)."]}

    train_r = train_pct / 100.0
    val_r   = val_pct   / 100.0

    errors: list[str] = []
    counts = {"train": 0, "val": 0, "test": 0}
    copied_annots = 0

    annot_dir = Path(custom_annot_folder.strip()) if custom_annot_folder.strip() else None
    if annot_dir and not annot_dir.is_dir():
        annot_dir = None

    if preserve_classes:
        groups = _gather_by_class(src_path)
    else:
        groups = {"": _gather_files(src_path)}

    all_files = [f for fl in groups.values() for f in fl]
    total = len(all_files)
    if total == 0:
        return {"train": 0, "val": 0, "test": 0, "annotations": 0,
                "errors": [f"Aucune image trouvée dans {src_dir}"]}

    idx = 0

    for cls, files in groups.items():
        if shuffle:
            files = files[:]
            random.shuffle(files)

        n = len(files)
        n_train = int(n * train_r)
        n_val   = int(n * val_r)

        splits = {
            "train": files[:n_train],
            "val":   files[n_train:n_train + n_val],
            "test":  files[n_train + n_val:],
        }

        for split_name, split_files in splits.items():
            # Ne rien créer et passer outre si 0 fichier pour ce sous-ensemble
            if not split_files:
                continue

            for f in split_files:
                idx += 1
                try:
                    # ── Dossiers de destination images / labels ───────────────
                    if separate_subfolders:
                        if cls and preserve_classes:
                            img_out_dir = dst_path / split_name / "images" / cls
                            lbl_out_dir = dst_path / split_name / "labels" / cls
                        else:
                            img_out_dir = dst_path / split_name / "images"
                            lbl_out_dir = dst_path / split_name / "labels"
                    else:
                        if cls and preserve_classes:
                            img_out_dir = dst_path / split_name / cls
                            lbl_out_dir = dst_path / split_name / cls
                        else:
                            img_out_dir = dst_path / split_name
                            lbl_out_dir = dst_path / split_name

                    img_out_dir.mkdir(parents=True, exist_ok=True)

                    # Copier l'image avec sécurité contre l'écrasement
                    dst_file = _safe_copy(f, img_out_dir)
                    counts[split_name] += 1

                    # Recherche et copie de l'annotation associée
                    ann_found = False

                    # 1. Cas dossier d'annotations séparé
                    if annot_dir:
                        for ext in ANNOTATION_EXTENSIONS:
                            ann = annot_dir / (f.stem + ext)
                            if ann.exists():
                                _safe_copy(ann, lbl_out_dir)
                                copied_annots += 1
                                ann_found = True
                                break

                    # 2. Cas annotations co-localisées
                    if not ann_found:
                        for ext in ANNOTATION_EXTENSIONS:
                            ann = f.with_suffix(ext)
                            if ann.exists():
                                _safe_copy(ann, lbl_out_dir)
                                copied_annots += 1
                                break

                except Exception as exc:
                    errors.append(f"{f.name} : {exc}")

                if progress_callback:
                    progress_callback(idx, total, f.name)

    return {**counts, "annotations": copied_annots, "errors": errors}
