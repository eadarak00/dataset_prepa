"""
build_exe.py — Script de génération d'exécutable autonome pour Windows et Linux.
"""
import sys
import subprocess

def build():
    print("=========================================")
    print("   Génération de l'exécutable GeestuPic")
    print("=========================================")
    
    # Check PyInstaller
    try:
        import PyInstaller
    except ImportError:
        print("[INFO] PyInstaller non trouvé. Installation en cours...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
    
    # Base Command
    cmd = [
        "pyinstaller",
        "--noconfirm",
        "--onefile",
        "--windowed",
        "--noupx",
        "--name", "GeestuPic"
    ]
    
    # Add version info on Windows if file exists
    import os
    if sys.platform.startswith("win") and os.path.exists("file_version_info.txt"):
        cmd.extend(["--version-file", "file_version_info.txt"])

    cmd.append("app.py")
    
    print(f"[INFO] Lancement de la compilation : {' '.join(cmd)}")
    subprocess.check_call(cmd)
    
    print("\n Compilation terminée avec succès !")
    print(" Le fichier exécutable se trouve dans le dossier : dist/")

if __name__ == "__main__":
    build()
