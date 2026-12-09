import ctypes
import sys

from PyQt6 import QtGui
from PyQt6.QtWidgets import QApplication

from src import standards
from src.ui.app_ui import AnalysisWindow


def main() -> None:
    if sys.platform == "win32":
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
            "AddyDev.SAM.AirfoilAnalysis.1"
        )

    app = QApplication(sys.argv)
    icon_path = str(standards.PROJECT_ROOT / "resources" / "app_icon.png")
    app.setWindowIcon(QtGui.QIcon(icon_path))

    window = AnalysisWindow()
    window.showMaximized()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
