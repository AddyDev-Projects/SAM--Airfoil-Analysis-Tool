import sys

from PyQt6 import QtGui
from PyQt6.QtWidgets import QApplication

from src import standards
from src.ui.app_ui import AnalysisWindow


def main() -> None:
    app = QApplication(sys.argv)
    app.setWindowIcon(QtGui.QIcon(str(standards.APP_ICON)))

    window = AnalysisWindow()
    window.showMaximized()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
