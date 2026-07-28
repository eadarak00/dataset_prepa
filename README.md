# LISC Image Converter — BMP to PNG

Application desktop développée en Python permettant de convertir automatiquement les images microscopiques du dataset **LISC (Lymphocyte Image Segmentation Collection)** du format **BMP** vers **PNG**, tout en conservant les annotations associées au format XML.

Ce projet s'inscrit dans un pipeline de **préparation et normalisation de datasets d'images médicales** destinés à l'entraînement de modèles d'intelligence artificielle en vision par ordinateur.

---

# Objectifs du projet

Les datasets d'images médicales utilisent souvent des formats différents :

* BMP pour LISC
* JPEG/JPG pour certains datasets publics
* PNG pour les pipelines IA modernes

Cette application permet de :

✅ Convertir les images BMP en PNG sans perte de qualité
✅ Préserver les annotations XML associées
✅ Organiser automatiquement les données converties
✅ Fournir une interface graphique simple pour les utilisateurs non techniques

---

# Fonctionnalités

## Conversion d'images

* Sélection du dossier contenant les images `.bmp`
* Conversion automatique :

```
image.bmp → image.png
```

* Conservation de la résolution originale
* Compression PNG sans perte

---

## Gestion des annotations

Pour chaque image convertie :

```
lisc_0001.bmp
lisc_0001.xml
```

devient :

```
lisc_0001.png
lisc_0001.xml
```

La relation image/annotation est donc conservée.

---

## Interface graphique

L'application propose :

* Sélecteur de dossier source
* Sélecteur de dossier destination
* Barre de progression
* Statut de conversion
* Messages de succès et d'erreur

---

# Aperçu de l'application

```
+---------------------------------------+
|       LISC BMP → PNG Converter        |
+---------------------------------------+

Dossier source BMP :

[ /datasets/lisc/train       ] [Choisir]


Dossier sortie :

[ /datasets/processed       ] [Choisir]


Progression :

████████████████ 100%


171/171 images converties


              [ Convertir ]

+---------------------------------------+
```

---

# Architecture du projet

```
lisc_converter/

│
├── app.py
│   └── Interface graphique Tkinter
│
├── src/
│   └── converter.py
│       └── Module de conversion BMP → PNG
│
├── requirements.txt
└── README.md
```

---

# Technologies utilisées

| Technologie | Utilisation           |
| ----------- | --------------------- |
| Python 3    | Langage principal     |
| Tkinter     | Interface graphique   |
| Pillow      | Traitement des images |
| pathlib     | Gestion des fichiers  |
| threading   | Conversion asynchrone |

---

# Installation & Lancement Simplifiés (Windows & Linux)

L'application est conçue pour être accessible à **tous les utilisateurs**, qu'ils soient développeurs ou non-techniciens.

---

## ⚡ Option 1 : Téléchargement direct (Aucune installation / Sans Python)

> **Destiné aux utilisateurs finaux (Non-techniciens, Chercheurs, Biologistes)**

1. Allez sur la page des **[Releases GitHub](https://github.com/eadarak00/dataset_prepa/releases)**.
2. Téléchargez la version correspondant à votre système :
   - **Windows** : Téléchargez `GeestuPic-Windows.exe`
   - **Linux** : Téléchargez `GeestuPic-Linux`
3. **Double-cliquez** sur le fichier pour lancer l'application immédiatement !
*(Aucune installation de Python ni de dépendance n'est requise).*

---

## 🚀 Option 2 : Lancement en 1 clic via Script

> **Destiné aux utilisateurs ayant cloné le projet**

### 🪟 Sur Windows :
Double-cliquez sur le fichier **`launch.bat`** :
*(Le script crée l'environnement virtuel, installe automatiquement les dépendances et lance l'interface).*

### 🐧 Sur Linux / macOS :
Ouvrez un terminal et exécutez :
```bash
./launch.sh
```

---

## 🐍 Option 3 : Lancement manuel via Python

```bash
# 1. Cloner le projet
git clone https://github.com/eadarak00/dataset_prepa.git
cd dataset_prepa

# 2. Créer et activer l'environnement virtuel
python3 -m venv .venv
source .venv/bin/activate  # Sur Windows: .venv\Scripts\activate.bat

# 3. Installer et lancer
pip install -r requirements.txt
python app.py
```

---

## 📦 Option 4 : Compiler votre propre exécutable local

Pour générer vous-même un fichier `.exe` ou un binaire Linux :
```bash
python build_exe.py
```
Le fichier généré sera disponible dans le dossier **`dist/`**.

---

## Étapes

### 1. Choisir le dossier source

Exemple :

```
datasets/raw/lisc/train
```

Contenant :

```
lisc_0001.bmp
lisc_0001.xml
lisc_0002.bmp
lisc_0002.xml
```

---

### 2. Choisir le dossier destination

Exemple :

```
datasets/processed/lisc/train
```

---

### 3. Cliquer sur "Convertir"

L'application génère :

```
datasets/processed/lisc/train/

├── images/
│
├── lisc_0001.png
├── lisc_0002.png
│
└── annotations/
│
├── lisc_0001.xml
└── lisc_0002.xml
```

---

# Contexte scientifique

Ce projet est utilisé dans le cadre de la préparation d'un corpus d'images sanguines pour des tâches de :

* Détection de cellules sanguines
* Classification des leucocytes
* Segmentation cellulaire
* Annotation assistée par intelligence artificielle


---

# Auteur

**El Hadji Abdou DRAME**

Master 2 Informatique — Génie Logiciel


