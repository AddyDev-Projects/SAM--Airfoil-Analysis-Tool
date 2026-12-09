import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
    PROJECT_ROOT = Path(sys._MEIPASS)
else:
    PROJECT_ROOT = Path(__file__).resolve().parent.parent

BIN_DIR = PROJECT_ROOT / "bin"
RESOURCES_DIR = PROJECT_ROOT / "resources"
APP_ICON = RESOURCES_DIR / "app_icon.png"

if sys.platform == "win32":
    XFOIL_EXE = BIN_DIR / "xfoil.exe"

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
