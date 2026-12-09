from pathlib import Path
import shutil
import sys

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent
BIN_DIR = PROJECT_ROOT / "bin"
RESOURCES_DIR = PROJECT_ROOT / "resources"
APP_ICON = RESOURCES_DIR / "app_icon.png"

if sys.platform == "win32":
    XFOIL_EXE = (PROJECT_ROOT / "xfoil.exe") if (PROJECT_ROOT / "xfoil.exe").exists() else (BIN_DIR / "xfoil.exe")
else:
    XFOIL_EXE = Path(shutil.which("xfoil") or (BIN_DIR / "xfoil"))

MAX_RE_STEPS = 12
DEFAULT_START_ALPHA = -10.0
DEFAULT_STOP_ALPHA = 20.0
DEFAULT_STEP_ALPHA = 1.0

DEFAULT_RE_START = 100000
DEFAULT_RE_STOP = 100000
DEFAULT_RE_STEP = 1000

DEFAULT_NACA_4 = "2412"
DEFAULT_NACA_5 = "23012"
DEFAULT_COLOR = "#4CAF50"
MAX_ALPHA_POINTS = 300

NACA_4_AIRFOIL = "NACA 4"
CUSTOM_AIRFOIL = "Custom"
NACA_5_AIRFOIL = "NACA 5"