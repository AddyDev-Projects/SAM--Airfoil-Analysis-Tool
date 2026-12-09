from pathlib import Path

from PyQt6.QtWidgets import (
    QColorDialog,
    QDialog,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
)

from src import standards
from src.core.foil_data import (
    AirFoil,
    FoilUtils,
    NACA_4_Standard_AirFoil,
    NACA_5_Standard_Airfoil,
)

DIALOG_STYLE = """
    QDialog {
        background-color: #20252B;
        border-radius: 15px;
    }
    QLabel {
        color: white;
        font-size: 13px;
    }
    QLineEdit {
        background-color: rgba(255, 255, 255, 0.08);
        color: white;
        border-radius: 8px;
        padding: 8px;
        border: 1px solid rgba(255, 255, 255, 0.10);
        font-size: 14px;
    }
"""

BUTTON_STYLE = """
    QPushButton {
        background-color: black;
        color: white;
        border-radius: 10px;
        font-weight: bold;
        padding: 8px;
        border: none;
    }
    QPushButton:hover {
        background-color: #222222;
    }
    QPushButton:pressed {
        background-color: #444444;
    }
"""


def parse_and_validate_reynolds(
    parent: QDialog,
    re_start_text: str,
    re_stop_text: str,
    re_step_text: str,
) -> tuple[float, float, float] | None:
    """Parses and validates Reynolds range inputs, showing an error dialog on failure."""
    start_raw = re_start_text.strip() or str(standards.DEFAULT_RE_START)
    stop_raw = re_stop_text.strip() or str(standards.DEFAULT_RE_STOP)
    step_raw = re_step_text.strip() or str(standards.DEFAULT_RE_STEP)

    try:
        re_start = float(start_raw)
        re_stop = float(stop_raw)
        re_step = float(step_raw)
    except ValueError:
        QMessageBox.critical(
            parent,
            "Invalid Reynolds Number",
            "Reynolds numbers and step must be valid numbers.",
        )
        return None

    if re_step <= 0:
        QMessageBox.critical(
            parent,
            "Invalid Step",
            "The Reynolds number step must be a positive number.",
        )
        return None

    if re_start > re_stop:
        QMessageBox.critical(
            parent,
            "Invalid Reynolds Range",
            "The starting Reynolds number must be less than or equal to the stopping Reynolds number.",
        )
        return None

    steps = int((re_stop - re_start) / re_step) + 1
    if steps > standards.MAX_RE_STEPS:
        QMessageBox.critical(
            parent,
            "Too Many Points",
            "The number of points to be generated is too high. Please reduce the Reynolds number range or increase the step.",
        )
        return None

    return re_start, re_stop, re_step


class AddNACA4StandardFoil(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Add Standard NACA 4 Digit Airfoil")
        self.resize(350, 280)
        self.selected_color = standards.DEFAULT_COLOR
        self.setStyleSheet(DIALOG_STYLE)

        layout = QVBoxLayout(self)

        self.naca_num_input = QLineEdit()
        self.naca_num_input.setPlaceholderText(
            f"NACA Number (e.g. {standards.DEFAULT_NACA_4})"
        )

        self.re_start_input = QLineEdit()
        self.re_start_input.setPlaceholderText(
            f"Reynolds Number Start (e.g. {standards.DEFAULT_RE_START})"
        )

        self.re_stop_num_input = QLineEdit()
        self.re_stop_num_input.setPlaceholderText(
            f"Reynolds Number Stop (e.g. {standards.DEFAULT_RE_STOP})"
        )

        self.re_step_input = QLineEdit()
        self.re_step_input.setPlaceholderText(
            f"Reynolds Number Step (e.g. {standards.DEFAULT_RE_STEP})"
        )

        color_layout = QHBoxLayout()
        self.color_preview = QFrame()
        self.color_preview.setFixedSize(40, 40)
        self._update_color_preview()

        self.color_btn = QPushButton("CHOOSE COLOR")
        self.color_btn.setStyleSheet(BUTTON_STYLE)
        self.color_btn.clicked.connect(self.pick_color)

        color_layout.addWidget(self.color_preview)
        color_layout.addWidget(self.color_btn)

        self.add_btn = QPushButton("ADD")
        self.add_btn.setStyleSheet(BUTTON_STYLE)
        self.add_btn.clicked.connect(self.add_foil)

        layout.addWidget(self.naca_num_input)
        layout.addWidget(self.re_start_input)
        layout.addWidget(self.re_stop_num_input)
        layout.addWidget(self.re_step_input)
        layout.addLayout(color_layout)
        layout.addStretch()
        layout.addWidget(self.add_btn)

    def _update_color_preview(self) -> None:
        self.color_preview.setStyleSheet(f"""
            QFrame {{
                background-color: {self.selected_color};
                border-radius: 10px;
                border: 1px solid rgba(255, 255, 255, 0.15);
            }}
        """)

    def pick_color(self) -> None:
        color = QColorDialog.getColor()
        if color.isValid():
            self.selected_color = color.name()
            self._update_color_preview()
            self.color_btn.setText("Color Selected")

    def add_foil(self) -> None:
        naca_num = self.naca_num_input.text().strip() or standards.DEFAULT_NACA_4

        if not FoilUtils.check_naca_4(naca_num):
            QMessageBox.critical(
                self,
                "Invalid NACA Number",
                "Please enter a valid 4-digit NACA number (e.g. 2412 or 0012).",
            )
            return

        re_values = parse_and_validate_reynolds(
            self,
            self.re_start_input.text(),
            self.re_stop_num_input.text(),
            self.re_step_input.text(),
        )
        if re_values is None:
            return

        re_start, re_stop, re_step = re_values
        self.foil_data = NACA_4_Standard_AirFoil(
            naca_num, re_start, re_stop, re_step, self.selected_color
        )
        self.accept()


class AddCustomFoil(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Add a Custom Airfoil")
        self.resize(350, 320)
        self.file_path = ""
        self.selected_color = standards.DEFAULT_COLOR
        self.setStyleSheet(DIALOG_STYLE)

        self.layout = QVBoxLayout(self)

        self.path_layout = QHBoxLayout()
        self.path_input = QLineEdit()
        self.path_input.setPlaceholderText("Enter a .dat file path")

        self.browse_btn = QPushButton("BROWSE")
        self.browse_btn.setStyleSheet(BUTTON_STYLE)
        self.browse_btn.clicked.connect(self.browse)

        self.path_layout.addWidget(self.path_input)
        self.path_layout.addWidget(self.browse_btn)

        self.color_layout = QHBoxLayout()
        self.color_preview = QFrame()
        self.color_preview.setFixedSize(40, 40)
        self._update_color_preview()

        self.color_btn = QPushButton("PICK COLOR")
        self.color_btn.setStyleSheet(BUTTON_STYLE)
        self.color_btn.clicked.connect(self.pick_color)

        self.color_layout.addWidget(self.color_preview)
        self.color_layout.addWidget(self.color_btn)

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Enter the name of the foil")

        self.re_start_input = QLineEdit()
        self.re_start_input.setPlaceholderText(
            f"Reynolds Number Start (e.g. {standards.DEFAULT_RE_START})"
        )

        self.re_stop_input = QLineEdit()
        self.re_stop_input.setPlaceholderText(
            f"Reynolds Number Stop (e.g. {standards.DEFAULT_RE_STOP})"
        )

        self.re_step_input = QLineEdit()
        self.re_step_input.setPlaceholderText(
            f"Reynolds Number Step (e.g. {standards.DEFAULT_RE_STEP})"
        )

        self.add_btn = QPushButton("ADD")
        self.add_btn.setStyleSheet(BUTTON_STYLE)
        self.add_btn.clicked.connect(self.add_foil)

        self.layout.addLayout(self.path_layout)
        self.layout.addLayout(self.color_layout)
        self.layout.addWidget(self.name_input)
        self.layout.addWidget(self.re_start_input)
        self.layout.addWidget(self.re_stop_input)
        self.layout.addWidget(self.re_step_input)
        self.layout.addWidget(self.add_btn)

    def _update_color_preview(self) -> None:
        self.color_preview.setStyleSheet(f"""
            QFrame {{
                background-color: {self.selected_color};
                border-radius: 10px;
                border: 1px solid rgba(255, 255, 255, 0.15);
            }}
        """)

    def browse(self) -> None:
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select Airfoil", "", "DAT Files (*.dat)"
        )
        if file_path:
            self.path_input.setText(file_path)
            self.file_path = file_path
            self.browse_btn.setText("Change File")

    def pick_color(self) -> None:
        color = QColorDialog.getColor()
        if color.isValid():
            self.selected_color = color.name()
            self._update_color_preview()

    def add_foil(self) -> None:
        name = self.name_input.text().strip()
        if not name:
            QMessageBox.critical(
                self, "Empty Name", "Enter a valid name for your airfoil."
            )
            return

        path_str = self.path_input.text().strip()
        if not path_str or not Path(path_str).is_file():
            QMessageBox.critical(
                self,
                "Invalid File",
                "The file path you entered is invalid or doesn't exist.",
            )
            return

        re_values = parse_and_validate_reynolds(
            self,
            self.re_start_input.text(),
            self.re_stop_input.text(),
            self.re_step_input.text(),
        )
        if re_values is None:
            return

        re_start, re_stop, re_step = re_values
        self.foil_data = AirFoil(
            name, re_start, re_stop, re_step, self.selected_color, file_path=path_str
        )
        self.accept()


class AddNACA5StandardFoil(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Add Standard NACA 5 Digit Airfoil")
        self.resize(350, 280)
        self.selected_color = standards.DEFAULT_COLOR
        self.setStyleSheet(DIALOG_STYLE)

        layout = QVBoxLayout(self)

        self.naca_num_input = QLineEdit()
        self.naca_num_input.setPlaceholderText(
            f"NACA Number (e.g. {standards.DEFAULT_NACA_5})"
        )

        self.re_start_input = QLineEdit()
        self.re_start_input.setPlaceholderText(
            f"Reynolds Number Start (e.g. {standards.DEFAULT_RE_START})"
        )

        self.re_stop_num_input = QLineEdit()
        self.re_stop_num_input.setPlaceholderText(
            f"Reynolds Number Stop (e.g. {standards.DEFAULT_RE_STOP})"
        )

        self.re_step_input = QLineEdit()
        self.re_step_input.setPlaceholderText(
            f"Reynolds Number Step (e.g. {standards.DEFAULT_RE_STEP})"
        )

        color_layout = QHBoxLayout()
        self.color_preview = QFrame()
        self.color_preview.setFixedSize(40, 40)
        self._update_color_preview()

        self.color_btn = QPushButton("CHOOSE COLOR")
        self.color_btn.setStyleSheet(BUTTON_STYLE)
        self.color_btn.clicked.connect(self.pick_color)

        color_layout.addWidget(self.color_preview)
        color_layout.addWidget(self.color_btn)

        self.add_btn = QPushButton("ADD")
        self.add_btn.setStyleSheet(BUTTON_STYLE)
        self.add_btn.clicked.connect(self.add_foil)

        layout.addWidget(self.naca_num_input)
        layout.addWidget(self.re_start_input)
        layout.addWidget(self.re_stop_num_input)
        layout.addWidget(self.re_step_input)
        layout.addLayout(color_layout)
        layout.addStretch()
        layout.addWidget(self.add_btn)

    def _update_color_preview(self) -> None:
        self.color_preview.setStyleSheet(f"""
            QFrame {{
                background-color: {self.selected_color};
                border-radius: 10px;
                border: 1px solid rgba(255, 255, 255, 0.15);
            }}
        """)

    def pick_color(self) -> None:
        color = QColorDialog.getColor()
        if color.isValid():
            self.selected_color = color.name()
            self._update_color_preview()
            self.color_btn.setText("Color Selected")

    def add_foil(self) -> None:
        naca_num = self.naca_num_input.text().strip() or standards.DEFAULT_NACA_5

        if not FoilUtils.check_naca_5(naca_num):
            QMessageBox.critical(
                self,
                "Invalid NACA Number",
                "Please enter a valid 5-digit NACA number (e.g. 23012).",
            )
            return

        re_values = parse_and_validate_reynolds(
            self,
            self.re_start_input.text(),
            self.re_stop_num_input.text(),
            self.re_step_input.text(),
        )
        if re_values is None:
            return

        re_start, re_stop, re_step = re_values
        self.foil_data = NACA_5_Standard_Airfoil(
            naca_num, re_start, re_stop, re_step, self.selected_color
        )
        self.accept()
