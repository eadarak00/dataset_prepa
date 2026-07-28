# Notes de Version — Release v1.0.0

**Projet :** Dataset Preparation Tool (Geestu-Pic)  
**Auteur :** El Hadji Abdou DRAME  
**Date :** 28 Juillet 2026  

---

## Présentation de la Version v1.0.0

Cette première version officielle (Release v1.0.0) apporte une solution complète, multiplateforme et sécurisée pour la préparation, la conversion et le partitionnement de jeux de données d'images médicales et biologiques.
---

## Fonctionnalités Incluses

### 1. Conversion d'Images Microscopiques
- Conversion par lots sans perte de qualité.
- Traitement multithreadé asynchrone pour préserver la réactivité de l'interface utilisateur.
- Préservation et synchronisation automatique des fichiers d'annotations XML associées.

### 2. Validation & Organisation de Datasets
- **Validation 1:1** : Contrôle d'intégrité garantissant que chaque image possède son fichier d'annotation XML.
- **Organisation & Renommage séquentiel** : Reformatage structuré et propre des dossiers de travail (`images/` et `annotations/`).
- **Partitionnement Train / Val / Test (Split)** : Découpage paramétrable du jeu de données pour l'entraînement de modèles d'intelligence artificielle (YOLO, UNet, Mask R-CNN).

### 3. Exécution Multiplateforme (Windows & Linux)
- **Fichiers exécutables autonomes** (`.exe` sur Windows et binaire sur Linux) ne nécessitant **aucune installation de Python**.
- **Scripts 1-clic** (`launch.bat` pour Windows, `launch.sh` pour Linux/macOS).
- **Script d'auto-compilation** (`python build_exe.py`).
- **Workflow GitHub Actions CI/CD** (`.github/workflows/build.yml`) pour la compilation automatique des releases.

### 4. Sécurité & Gouvernance du Code
- Fichiers **`.github/CODEOWNERS`** et **`OWNERS`** configurés pour la protection de la branche `main`.
- Architecture modulaire et propre (1 commit individuel par fichier).

---

## Guide de Téléchargement

| Fichier à télécharger | Système d'exploitation | Description |
| :--- | :--- | :--- |
| **`GeestuPic-Windows.exe`** | **Windows 10 / 11** | Application autonome (Double-cliquer pour exécuter) |
| **`GeestuPic-Windows-Portable.zip`** | **Windows 10 / 11** | Version portable ZIP (Évite les alertes Defender) |
| **`GeestuPic-Linux`** | **Linux (Ubuntu, Debian, Fedora)** | Binaire autonome (`chmod +x GeestuPic-Linux` puis exécution) |
| **`Source code (zip / tar.gz)`** | **Tous systèmes** | Code source complet avec scripts `launch.bat` et `launch.sh` |

---

## Empreintes Numériques de Sécurité (SHA-256 Checksums)

| Artefact de Release | Taille | Empreinte SHA-256 |
| :--- | :--- | :--- |
| **`GeestuPic-Windows.exe`** | **18.4 MB** | `836b0cd9dd372fc70884bc839c43bcbb0ae1706a3faa1cbe7a616e6fe1992ef1` |
| **`GeestuPic-Linux`** | **29.0 MB** | `738d76bbf2983c4828668e334a8eb027742d810190db82792e04eae453ec4d41` |
