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
    
    # Exclude unused standard library and PIL modules to maximize size reduction (Mo)
    excludes = [
        # Unused standard modules
        "unittest", "doctest", "pydoc", "sqlite3", "curses", "setuptools", "distutils",
        "email", "html", "http", "xmlrpc", "urllib", "ftplib", "poplib", "imaplib", "smtplib",
        "asyncio", "multiprocessing", "concurrent", "lib2to3", "pygments", "tkinter.test",
        # Unused PIL image format plugins (App only needs PNG, BMP, JPG, JPEG)
        "PIL.PdfImagePlugin", "PIL.EpsImagePlugin", "PIL.FtkImagePlugin",
        "PIL.GimpPaletteFile", "PIL.GimpGradientFile", "PIL.IcnsImagePlugin",
        "PIL.IptcImagePlugin", "PIL.McIdasImagePlugin", "PIL.MicImagePlugin",
        "PIL.MpoImagePlugin", "PIL.PcdImagePlugin", "PIL.PcxImagePlugin",
        "PIL.PixarImagePlugin", "PIL.PsdImagePlugin", "PIL.SgiImagePlugin",
        "PIL.SpiderImagePlugin", "PIL.SunImagePlugin", "PIL.TgaImagePlugin",
        "PIL.TiffImagePlugin", "PIL.WmfImagePlugin", "PIL.XbmImagePlugin",
        "PIL.XpmImagePlugin", "PIL.XVThumbImagePlugin"
    ]
    
    # Base Command with bytecode optimization (--optimize 2)
    cmd = [
        "pyinstaller",
        "--noconfirm",
        "--onefile",
        "--windowed",
        "--optimize", "2",
        "--noupx",
        "--name", "GeestuPic"
    ]
    
    for exc in excludes:
        cmd.extend(["--exclude-module", exc])
        
    if not sys.platform.startswith("win"):
        cmd.append("--strip")
    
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
