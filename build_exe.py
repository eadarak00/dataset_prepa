"""
build_exe.py — Script de génération d'exécutable autonome pour Windows et Linux.
"""
import sys
import subprocess

def build():
    print("=========================================")
    print("   Génération de l'exécutable GeistuPic")
    print("=========================================")
    
    # Check PyInstaller
    try:
        import PyInstaller
    except ImportError:
        print("[INFO] PyInstaller non trouvé. Installation en cours...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
    
    # Command
    cmd = [
        "pyinstaller",
        "--noconfirm",
        "--onefile",
        "--windowed",
        "--name", "GeistuPic",
        "app.py"
    ]
    
    print(f"[INFO] Lancement de la compilation : {' '.join(cmd)}")
    subprocess.check_call(cmd)
    
    print("\n✅ Compilation terminée avec succès !")
    print("📁 Le fichier exécutable se trouve dans le dossier : dist/")

if __name__ == "__main__":
    build()
