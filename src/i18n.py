"""
i18n.py — Textes de l'interface en Français uniquement.
"""
from __future__ import annotations

_CURRENT_LANG = "fr"

STRINGS = {
    "fr": {
        "app_title": "Outil de Préparation de Dataset",
        "tool_conversion": "Conversion d'images",
        "tool_split": "Séparation dataset",
        "tool_rename": "Renommage",
        "tool_organize": "Organisation",
        "tool_validate": "Validation",

        "btn_browse": " Parcourir",
        "btn_create_folder": "➕ Créer dossier",
        "tooltip_browse": "Parcourir l'explorateur de fichiers",
        "tooltip_create_folder": "Créer un nouveau dossier propre immédiatement",
        "tooltip_entry_folder": "Glissez-déposez un dossier ici ou cliquez Parcourir",
        "src_folder_label": "Dossier source",
        "dst_folder_label": "Dossier de destination",
        "out_folder_label": "Dossier de sortie",
        "annot_folder_label": "Dossier d'annotations (optionnel)",
    }
}


def tr(key: str, default: str = "") -> str:
    return STRINGS["fr"].get(key, default or key)
