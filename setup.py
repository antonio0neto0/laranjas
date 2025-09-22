from cx_Freeze import setup, Executable
import sys

# Base 'Win32GUI' para evitar console (Windows)
base = "Win32GUI" if sys.platform == "win32" else None

setup(
    name="Laranjas",
    version="1.0",
    description="Sistema de Manutenção",
    options={
        "build_exe": {
            "packages": ["os", "pandas", "pyarrow", "customtkinter", "PIL", "fpdf", "openpyxl"],
            "include_files": [
                "laranja.ico",          # ícone da aplicação
                "arquivos.txt",
                "Ajuda.txt"
            ],
        }
    },
    executables=[Executable("main.py", base=base, icon="laranja.ico")]
)
