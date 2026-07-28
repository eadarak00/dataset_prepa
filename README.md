# Dataset Preparation Tool (Geestu-Pic)

Application desktop de préparation, normalisation et structuration de jeux de données d'images médicales et biologiques (notamment le dataset **LISC - Lymphocyte Image Segmentation Collection**).

Ce logiciel permet d'automatiser le traitement des images microscopiques (conversion BMP vers PNG sans perte), la gestion synchrone des fichiers d'annotations XML, la validation de structure, l'organisation automatique ainsi que la division des données en sous-ensembles d'entraînement, de validation et de test (train / val / test).

---

## Objectifs et Fonctionnalités

### Conversion d'Images & Traitement Asynchrone
- Conversion batch des images du format BMP vers PNG sans perte de qualité.
- Préservation intégrale des résolutions originales.
- Exécution asynchrone multithreadée garantissant une interface fluide sans blocage.

### Maintien de l'Intégrité des Annotations
- Synchronisation automatique entre les images converties (`.png`) et leurs annotations associées (`.xml`).
- Structuration automatique des répertoires de sortie (`images/` et `annotations/`).

### Outils de Préparation de Dataset
- **Validation de Dataset** : Vérification de la correspondance 1:1 entre images et annotations.
- **Organisation & Renommage** : Renommage séquentiel et structuré des éléments du dataset.
- **Division de Dataset (Split)** : Répartition personnalisée des données en ensembles `train`, `val` et `test`.

---

## Installation et Utilisation

L'application est compatible avec les systèmes **Windows** et **Linux**.

### Option 1 : Exécutable Autonome (Recommandé pour utilisateurs non-techniciens)

Cette option ne nécessite aucune installation préalable de Python ou de dépendances.

1. Téléchargez la dernière version correspondant à votre système d'exploitation depuis la section **Releases** du dépôt GitHub :
   - **Windows** : `GeestuPic-Windows.exe`
   - **Linux** : `GeestuPic-Linux`
2. Exécutez le fichier téléchargé pour lancer l'application immédiatement.

---

### Option 2 : Lancement Automatique via Script (Utilisateurs du dépôt)

#### Sur Windows
Exécutez le script d'initialisation automatique :
```cmd
launch.bat
```

#### Sur Linux
Rendez le script exécutable et lancez-le :
```bash
chmod +x launch.sh
./launch.sh
```
*Le script se charge de créer l'environnement virtuel `.venv`, d'installer les dépendances requises et d'exécuter l'application.*

---

### Option 3 : Lancement Manuel via Python

#### 1. Clonage du dépôt
```bash
git clone https://github.com/eadarak00/dataset_prepa.git
cd dataset_prepa
```

#### 2. Création et activation de l'environnement virtuel
- **Linux / macOS** :
  ```bash
  python3 -m venv .venv
  source .venv/bin/activate
  ```
- **Windows** :
  ```cmd
  python -m venv .venv
  .venv\Scripts\activate.bat
  ```

#### 3. Installation des dépendances et exécution
```bash
pip install -r requirements.txt
python app.py
```

---

### Option 4 : Compilation d'un Exécutable Autonome

Pour générer un exécutable binaire autonome localement :
```bash
python build_exe.py
```
Le fichier binaire généré sera disponible dans le dossier `dist/`.

---

## Architecture du Projet

```text
geestu-pic/
├── app.py                  # Point d'entrée principal de l'application
├── build_exe.py            # Script de compilation autonome (PyInstaller)
├── launch.bat              # Script de lancement automatique pour Windows
├── launch.sh               # Script de lancement automatique pour Linux
├── requirements.txt        # Liste des dépendances Python
├── LICENSE                 # Licence logicielle (MIT)
├── README.md               # Documentation du projet
└── src/
    ├── converter.py        # Module de conversion d'images BMP vers PNG
    ├── validator.py        # Module de validation d'intégrité du dataset
    ├── organizer.py        # Module d'organisation des répertoires
    ├── renamer.py          # Module de renommage séquentiel
    ├── splitter.py         # Module de découpage du dataset (train/val/test)
    ├── i18n.py             # Module d'internationalisation
    └── ui/
        ├── theme.py        # Système de design et gestion des thèmes
        ├── widgets.py      # Composants graphiques réutilisables
        ├── icons.py        # Vectoriel et éléments visuels
        └── panels/         # Vues et panneaux graphiques de l'interface
```

---

## Technologies Utilisées

| Technologie | Rôle dans le projet |
| :--- | :--- |
| **Python 3** | Langage de programmation principal |
| **Tkinter / CustomTkinter** | Interface graphique utilisateur (GUI) |
| **Pillow (PIL)** | Traitement et conversion des images d'entrée/sortie |
| **Pathlib** | Gestion de la compatibilité des chemins de fichiers multiplateformes |
| **Threading** | Traitement asynchrone non-bloquant des opérations lourdes |
| **PyInstaller** | Compilation en exécutables autonomes multiplateformes |

---

## Contexte et Applications

Ce logiciel s'inscrit dans les travaux de préparation de corpus de données microscopiques et d'imagerie médicale destinés à l'apprentissage automatique et à la vision par ordinateur :

- Classification et segmentation des leucocytes (globules blancs).
- Détection et comptage de cellules sanguines.
- Normalisation de datasets hétérogènes pour modèles Deep Learning (YOLO, UNet, Mask R-CNN).

---

## Licence & Auteur

### Auteur
**El Hadji Abdou DRAME**  
Master 2 Informatique — Génie Logiciel  

### Licence
Ce projet est distribué sous la licence **MIT**. Consulter le fichier `LICENSE` pour plus de détails.
