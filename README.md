# Dataset Preparation Tool (Geestu-Pic)

Application desktop de préparation, normalisation et structuration de jeux de données.

---

## Guide d'Installation et d'Exécution

L'application est entièrement compatible avec les systèmes **Windows** et **Linux**. Plusieurs méthodes sont proposées selon votre profil d'utilisateur.

### Choisir la méthode adaptée à votre besoin

| Profil utilisateur | Méthode recommandée | Prérequis |
| :--- | :--- | :--- |
| **Utilisateur non-technicien / Chercheur** | **Méthode 1 : Exécutable autonome** | Aucun (Pas besoin de Python) |
| **Utilisateur ayant cloné le dépôt** | **Méthode 2 : Script 1-clic** | Python 3.8+ préinstallé |
| **Développeur / Contributeur** | **Méthode 3 : Installation Python** | Python 3.8+, Git |
| **Créateur de distribution** | **Méthode 4 : Compilation autonome** | PyInstaller |

---

### Méthode 1 : Exécutable Autonome (Sans installation / Sans Python)

Cette méthode est la plus simple et la plus rapide. Elle ne nécessite aucune installation de Python ni aucune configuration technique.

1. Rendez-vous sur la page des **[Releases GitHub](https://github.com/eadarak00/dataset_prepa/releases)**.
2. Téléchargez le fichier correspondant à votre système d'exploitation :
   - **Windows (Fichier unique)** : Téléchargez `GeestuPic-Windows.exe`
   - **Windows (Version Portable ZIP - Évite SmartScreen)** : Téléchargez `GeestuPic-Windows-Portable.zip`
   - **Linux** : Téléchargez `GeestuPic-Linux`
3. Exécution :
   - **Sur Windows** : Double-cliquez sur `GeestuPic-Windows.exe`.
   - **Sur Linux** : Rendez le fichier exécutable (`chmod +x GeestuPic-Linux`) puis lancez-le (`./GeestuPic-Linux`).

> [!NOTE]
> **Avertissement Windows Defender / SmartScreen (Faux-Positif) :**  
> Les fichiers `.exe` générés via PyInstaller et non signés numériquement peuvent être bloqués par Windows Defender (ex: *"Fichier contient un virus"* ou *"Windows a protégé votre ordinateur"*).  
> **Il s'agit d'un faux-positif connu des exécutables Python.**  
> - Pour exécuter : cliquez sur **Informations complémentaires** puis **Exécuter quand même**, ou autorisez le fichier dans l'historique de protection de Windows Defender.  
> - **Alternative recommandée** : Utilisez la **Méthode 2 (`launch.bat`)**, qui ne déclenche aucun blocage antivirus.

### Méthode 2 : Lancement en 1 Clic via Script Automatique

Si vous avez téléchargé ou cloné le code source du projet, des scripts de lancement automatique gèrent la création de l'environnement virtuel et l'installation des dépendances à votre place.

#### Sur Windows
Double-cliquez sur le fichier **`launch.bat`** ou exécutez-le dans une invite de commande :
```cmd
launch.bat
```

#### Sur Linux / macOS
Ouvrez un terminal dans le dossier du projet et exécutez :
```bash
chmod +x launch.sh
./launch.sh
```

*Le script vérifie la présence de Python, crée l'environnement virtuel `.venv`, installe la bibliothèque `Pillow` et démarre l'application.*

---

### Méthode 3 : Installation Manuel via Python (Mode Développeur)

Pour installer et exécuter l'application manuellement dans un environnement virtuel Python dédié :

#### 1. Clonage du dépôt Git
```bash
git clone https://github.com/eadarak00/dataset_prepa.git
cd dataset_prepa
```

#### 2. Création et activation de l'environnement virtuel
- **Sur Linux / macOS** :
  ```bash
  python3 -m venv .venv
  source .venv/bin/activate
  ```
- **Sur Windows** :
  ```cmd
  python -m venv .venv
  .venv\Scripts\activate.bat
  ```

#### 3. Installation des dépendances
```bash
pip install -r requirements.txt
```

#### 4. Lancement de l'application
```bash
python app.py
```

---

### Méthode 4 : Compilation d'un Exécutable Autonome Local

Pour générer vous-même un fichier exécutable autonome (`.exe` sur Windows ou binaire sous Linux) à partir du code source :

```bash
python build_exe.py
```
Le fichier exécutable résultant sera automatiquement placé dans le répertoire `dist/`.

---

## Fonctionnalités Principales

### Traitement et Conversion d'Images
- Conversion batch des images microscopiques du format BMP vers PNG sans perte de qualité.
- Maintien strict de la résolution et de la fidélité des pixels d'origine.
- Exécution multithreadée asynchrone garantissant une interface fluide durant les traitements longs.

### Gestion et Synchronisation des Annotations
- Association et synchronisation automatique des fichiers d'annotation XML avec leurs images respectives.
- Séparation structurée dans des répertoires distincts `images/` et `annotations/`.

### Outils de Gestion de Dataset
- **Validation d'Intégrité** : Vérification de la correspondance 1:1 entre les images et leurs annotations XML.
- **Organisation & Renommage** : Normalisation et renommage séquentiel des fichiers du jeu de données.
- **Partitionnement (Split)** : Répartition paramétrable des données en sous-ensembles d'entraînement (`train`), de validation (`val`) et de test (`test`).

---

## Technologies Utilisées

| Composant | Technologie | Description |
| :--- | :--- | :--- |
| **Langage** | Python 3.8+ | Langage principal du projet |
| **Interface Graphique** | Tkinter / CustomTkinter | Interface graphique utilisateur native |
| **Traitement d'images** | Pillow (PIL) | Manipulation et conversion sans perte des images |
| **Gestion des chemins** | Pathlib | Support natif multiplateforme (Windows / Linux) |
| **Asynchronisme** | Threading | Exécution des tâches lourdes en arrière-plan |
| **Compilation** | PyInstaller | Génération des fichiers exécutables autonomes |

---

## Contexte et Applications

Ce logiciel est conçu pour simplifier la préparation de jeux de données en imagerie médicale et cellulaire :

- Segmentation et classification des leucocytes (globules blancs).
- Détection et comptage de cellules sanguines.
- Normalisation de datasets d'apprentissage automatique (YOLO, UNet, Mask R-CNN).

---

## Licence & Auteur

### Auteur
**El Hadji Abdou DRAME**  
Master 2 Informatique — Génie Logiciel  

### Licence
Ce projet est sous licence **MIT**. Consulter le fichier `LICENSE` pour plus d'informations.
