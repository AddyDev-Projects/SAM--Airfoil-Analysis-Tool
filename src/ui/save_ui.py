import re
from pathlib import Path

from PyQt6.QtWidgets import (
    QDialog,
    QFileDialog,
    QHBoxLayout,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
)

from src.ui.add_ui import BUTTON_STYLE, DIALOG_STYLE

INVALID_CHARS = r'[<>:"/\\|?*\n\r\t]'

RESERVED_NAMES = {
    "CON",
    "PRN",
    "AUX",
    "NUL",
    *(f"COM{i}" for i in range(1, 10)),
    *(f"LPT{i}" for i in range(1, 10)),
}


class SaveProject(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Save Project")
        self.resize(350, 220)
        self.file_path = ""
        self.project_name = ""
        self.setStyleSheet(DIALOG_STYLE)

        self.layout = QVBoxLayout(self)
        self.path_layout = QHBoxLayout()

        self.path_input = QLineEdit()
        self.path_input.setPlaceholderText("Enter the path to a directory")

        self.browse_btn = QPushButton("BROWSE")
        self.browse_btn.setStyleSheet(BUTTON_STYLE)
        self.browse_btn.clicked.connect(self.browse)

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Enter project name")

        self.save_btn = QPushButton("SAVE")
        self.save_btn.setStyleSheet(BUTTON_STYLE)
        self.save_btn.clicked.connect(self.save_project)

        self.path_layout.addWidget(self.path_input)
        self.path_layout.addWidget(self.browse_btn)

        self.layout.addLayout(self.path_layout)
        self.layout.addWidget(self.name_input)
        self.layout.addWidget(self.save_btn)

    def browse(self) -> None:
        folder_path = QFileDialog.getExistingDirectory(self, "Select Folder")
        if folder_path:
            self.path_input.setText(folder_path)
            self.file_path = folder_path
            self.browse_btn.setText("Change Folder")

    @staticmethod
    def is_valid_filename(name: str) -> bool:
        if not name.strip():
            return False
        if re.search(INVALID_CHARS, name):
            return False
        if name.endswith((" ", ".")):
            return False
        return Path(name).stem.upper() not in RESERVED_NAMES

    def save_project(self) -> None:
        raw_dir = self.path_input.text().strip()
        raw_name = self.name_input.text().strip()

        if raw_name.lower().endswith(".json"):
            raw_name = raw_name[:-5]

        if not raw_name or not SaveProject.is_valid_filename(raw_name):
            QMessageBox.critical(
                self,
                "Project Name Invalid",
                "The project name is not valid. Enter a project name with no special characters.",
            )
            return

        if not raw_dir or not Path(raw_dir).is_dir():
            QMessageBox.critical(
                self,
                "Invalid Folder Path",
                "The path given is invalid. Please check if the folder exists.",
            )
            return

        self.file_path = raw_dir
        self.project_name = raw_name
        self.accept()


class LoadProject(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Load Project")
        self.resize(350, 180)
        self.file_path = ""
        self.setStyleSheet(DIALOG_STYLE)

        self.layout = QVBoxLayout(self)
        self.path_layout = QHBoxLayout()

        self.path_input = QLineEdit()
        self.path_input.setPlaceholderText("Enter the path to a .json project file")

        self.browse_btn = QPushButton("BROWSE")
        self.browse_btn.setStyleSheet(BUTTON_STYLE)
        self.browse_btn.clicked.connect(self.browse)

        self.load_btn = QPushButton("LOAD")
        self.load_btn.setStyleSheet(BUTTON_STYLE)
        self.load_btn.clicked.connect(self.load_project)

        self.path_layout.addWidget(self.path_input)
        self.path_layout.addWidget(self.browse_btn)

        self.layout.addLayout(self.path_layout)
        self.layout.addWidget(self.load_btn)

    def browse(self) -> None:
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select a file", "", "JSON Files (*.json)"
        )
        if file_path:
            self.path_input.setText(file_path)
            self.file_path = file_path
            self.browse_btn.setText("Change File")

    def load_project(self) -> None:
        raw_path = self.path_input.text().strip()
        if not raw_path or not Path(raw_path).is_file():
            QMessageBox.critical(
                self,
                "Invalid File Path",
                "The path given is invalid. Please check if the file exists.",
            )
            return

        self.file_path = raw_path
        self.accept()
