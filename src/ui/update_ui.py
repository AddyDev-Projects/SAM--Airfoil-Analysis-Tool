from __future__ import annotations

from typing import TYPE_CHECKING

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QColorDialog,
    QComboBox,
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QSlider,
    QVBoxLayout,
    QWidget,
)

from src import standards
from src.core.foil_data import (
    AirFoil,
    FoilUtils,
    NACA_4_Standard_AirFoil,
    NACA_5_Standard_Airfoil,
)
from src.ui.add_ui import BUTTON_STYLE, DIALOG_STYLE

if TYPE_CHECKING:
    from src.ui.support_widgets import AirfoilCard


def parse_and_validate_reynolds_update(
    parent: QDialog,
    start_text: str,
    stop_text: str,
    step_text: str,
    current_start: float,
    current_stop: float,
    current_step: float,
) -> tuple[float, float, float] | None:
    try:
        re_start = (
            float(start_text.strip()) if start_text.strip() else float(current_start)
        )
        re_stop = float(stop_text.strip()) if stop_text.strip() else float(current_stop)
        re_step = float(step_text.strip()) if step_text.strip() else float(current_step)
    except ValueError:
        QMessageBox.critical(
            parent,
            "Invalid Input",
            "Please enter valid numbers for the Reynolds number parameters.",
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


class ISliderBar(QWidget):
    valueChanged = pyqtSignal(float)

    def __init__(
        self, minimum: int = 0, maximum: int = 100, step: int = 1, default: int = 0
    ):
        super().__init__()
        self.minimum = minimum
        self.maximum = maximum
        self.step = step

        layout = QHBoxLayout(self)

        self.slider = QSlider(Qt.Orientation.Horizontal)
        self.slider.setMinimum(minimum)
        self.slider.setMaximum(maximum)
        self.slider.setValue(default)

        self.input = QLineEdit(str(default))
        self.input.setFixedWidth(70)

        layout.addWidget(self.slider)
        layout.addWidget(self.input)

        self.slider.sliderReleased.connect(self.slider_changed)
        self.input.editingFinished.connect(self.input_changed)

    def slider_changed(self) -> None:
        value = self.slider.value()
        self.input.setText(str(value))
        self.valueChanged.emit(value)

    def input_changed(self) -> None:
        try:
            value = int(float(self.input.text()))
        except ValueError:
            self.input.setText(str(self.slider.value()))
            return

        value = max(self.minimum, min(self.maximum, value))
        self.slider.setValue(value)
        self.input.setText(str(value))
        self.valueChanged.emit(value)


class UpdateNACA4StandardFoil(QDialog):
    def __init__(self, foil_data: NACA_4_Standard_AirFoil):
        super().__init__()
        self.foil_data = foil_data
        self.setWindowTitle("Update Standard NACA 4 Digit Airfoil")
        self.resize(350, 500)
        self.setStyleSheet(DIALOG_STYLE)

        layout = QVBoxLayout(self)

        self.digit1_slider = ISliderBar(
            minimum=0, maximum=9, default=int(self.foil_data.naca_num[0])
        )
        self.digit2_slider = ISliderBar(
            minimum=0, maximum=9, default=int(self.foil_data.naca_num[1])
        )
        self.digit3_slider = ISliderBar(
            minimum=0, maximum=9, default=int(self.foil_data.naca_num[2])
        )
        self.digit4_slider = ISliderBar(
            minimum=0, maximum=9, default=int(self.foil_data.naca_num[3])
        )

        layout.addWidget(QLabel("First NACA Digit"))
        layout.addWidget(self.digit1_slider)
        layout.addWidget(QLabel("Second NACA Digit"))
        layout.addWidget(self.digit2_slider)
        layout.addWidget(QLabel("Third NACA Digit"))
        layout.addWidget(self.digit3_slider)
        layout.addWidget(QLabel("Fourth NACA Digit"))
        layout.addWidget(self.digit4_slider)

        self.re_start_input = QLineEdit()
        self.re_start_input.setPlaceholderText(
            f"Re start (default: {self.foil_data.reynolds_num_start})"
        )

        self.re_end_input = QLineEdit()
        self.re_end_input.setPlaceholderText(
            f"Re end (default: {self.foil_data.reynolds_num_stop})"
        )

        self.re_step_input = QLineEdit()
        self.re_step_input.setPlaceholderText(
            f"Re step (default: {self.foil_data.reynolds_num_step})"
        )

        color_layout = QHBoxLayout()
        self.color_preview = QFrame()
        self.color_preview.setFixedSize(40, 40)
        self._update_color_preview()

        self.color_btn = QPushButton("PICK COLOR")
        self.color_btn.setFixedHeight(40)
        self.color_btn.setStyleSheet(BUTTON_STYLE)
        self.color_btn.clicked.connect(self.pick_color)

        color_layout.addWidget(self.color_preview)
        color_layout.addWidget(self.color_btn)

        layout.addLayout(color_layout)
        layout.addWidget(self.re_start_input)
        layout.addWidget(self.re_end_input)
        layout.addWidget(self.re_step_input)

        self.update_btn = QPushButton("UPDATE")
        self.update_btn.setFixedHeight(45)
        self.update_btn.setStyleSheet(BUTTON_STYLE)
        self.update_btn.clicked.connect(self.update_foil_data)

        layout.addWidget(self.update_btn)

    def _update_color_preview(self) -> None:
        self.color_preview.setStyleSheet(f"""
            QFrame {{
                background-color: {self.foil_data.color};
                border-radius: 10px;
                border: 1px solid rgba(255, 255, 255, 0.15);
            }}
        """)

    def pick_color(self) -> None:
        color = QColorDialog.getColor()
        if color.isValid():
            self.foil_data.color = color.name()
            self._update_color_preview()

    def update_foil_data(self) -> None:
        naca_num = (
            f"{self.digit1_slider.slider.value()}"
            f"{self.digit2_slider.slider.value()}"
            f"{self.digit3_slider.slider.value()}"
            f"{self.digit4_slider.slider.value()}"
        )

        if not FoilUtils.check_naca_4(naca_num):
            QMessageBox.critical(
                self,
                "Invalid NACA Digits",
                "Please enter a valid 4-digit NACA number (e.g. 2412 or 0012).",
            )
            return

        re_values = parse_and_validate_reynolds_update(
            self,
            self.re_start_input.text(),
            self.re_end_input.text(),
            self.re_step_input.text(),
            self.foil_data.reynolds_num_start,
            self.foil_data.reynolds_num_stop,
            self.foil_data.reynolds_num_step,
        )
        if re_values is None:
            return

        self.foil_data.naca_num = naca_num
        self.foil_data.name = f"NACA {naca_num}"
        (
            self.foil_data.reynolds_num_start,
            self.foil_data.reynolds_num_stop,
            self.foil_data.reynolds_num_step,
        ) = re_values
        self.accept()


class UpdateCustomFoil(QDialog):
    def __init__(self, foil_data: AirFoil):
        super().__init__()
        self.foil_data = foil_data
        self.setWindowTitle("Update Custom Airfoil")
        self.resize(350, 300)
        self.setStyleSheet(DIALOG_STYLE)

        layout = QVBoxLayout(self)

        self.re_start_input = QLineEdit()
        self.re_start_input.setPlaceholderText(
            f"Re start (default: {self.foil_data.reynolds_num_start})"
        )

        self.re_end_input = QLineEdit()
        self.re_end_input.setPlaceholderText(
            f"Re end (default: {self.foil_data.reynolds_num_stop})"
        )

        self.re_step_input = QLineEdit()
        self.re_step_input.setPlaceholderText(
            f"Re step (default: {self.foil_data.reynolds_num_step})"
        )

        color_layout = QHBoxLayout()
        self.color_preview = QFrame()
        self.color_preview.setFixedSize(40, 40)
        self._update_color_preview()

        self.color_btn = QPushButton("PICK COLOR")
        self.color_btn.setFixedHeight(40)
        self.color_btn.setStyleSheet(BUTTON_STYLE)
        self.color_btn.clicked.connect(self.pick_color)

        color_layout.addWidget(self.color_preview)
        color_layout.addWidget(self.color_btn)

        layout.addLayout(color_layout)
        layout.addWidget(self.re_start_input)
        layout.addWidget(self.re_end_input)
        layout.addWidget(self.re_step_input)

        self.update_btn = QPushButton("UPDATE")
        self.update_btn.setFixedHeight(45)
        self.update_btn.setStyleSheet(BUTTON_STYLE)
        self.update_btn.clicked.connect(self.update_foil_data)

        layout.addWidget(self.update_btn)

    def _update_color_preview(self) -> None:
        self.color_preview.setStyleSheet(f"""
            QFrame {{
                background-color: {self.foil_data.color};
                border-radius: 10px;
                border: 1px solid rgba(255, 255, 255, 0.15);
            }}
        """)

    def pick_color(self) -> None:
        color = QColorDialog.getColor()
        if color.isValid():
            self.foil_data.color = color.name()
            self._update_color_preview()

    def update_foil_data(self) -> None:
        re_values = parse_and_validate_reynolds_update(
            self,
            self.re_start_input.text(),
            self.re_end_input.text(),
            self.re_step_input.text(),
            self.foil_data.reynolds_num_start,
            self.foil_data.reynolds_num_stop,
            self.foil_data.reynolds_num_step,
        )
        if re_values is None:
            return

        (
            self.foil_data.reynolds_num_start,
            self.foil_data.reynolds_num_stop,
            self.foil_data.reynolds_num_step,
        ) = re_values
        self.accept()


class UpdateNACA5StandardFoil(QDialog):
    def __init__(self, foil_data: NACA_5_Standard_Airfoil):
        super().__init__()
        self.foil_data = foil_data
        self.setWindowTitle("Update Standard NACA 5 Digit Airfoil")
        self.resize(350, 500)
        self.setStyleSheet(DIALOG_STYLE)

        layout = QVBoxLayout(self)

        self.digit1_slider = ISliderBar(
            minimum=1, maximum=6, default=int(self.foil_data.naca_num[0])
        )
        self.digit2_slider = ISliderBar(
            minimum=1, maximum=5, default=int(self.foil_data.naca_num[1])
        )
        self.digit3_slider = ISliderBar(
            minimum=0, maximum=1, default=int(self.foil_data.naca_num[2])
        )
        self.digit4_slider = ISliderBar(
            minimum=0, maximum=4, default=int(self.foil_data.naca_num[3])
        )
        self.digit5_slider = ISliderBar(
            minimum=0, maximum=9, default=int(self.foil_data.naca_num[4])
        )

        layout.addWidget(QLabel("First NACA Digit"))
        layout.addWidget(self.digit1_slider)
        layout.addWidget(QLabel("Second NACA Digit"))
        layout.addWidget(self.digit2_slider)
        layout.addWidget(QLabel("Third NACA Digit"))
        layout.addWidget(self.digit3_slider)
        layout.addWidget(QLabel("Fourth NACA Digit"))
        layout.addWidget(self.digit4_slider)
        layout.addWidget(QLabel("Fifth NACA Digit"))
        layout.addWidget(self.digit5_slider)

        self.digit2_slider = ISliderBar(
            minimum=1, maximum=5, default=int(self.foil_data.naca_num[1])
        )
        self.digit3_slider = ISliderBar(
            minimum=0, maximum=1, default=int(self.foil_data.naca_num[2])
        )
        self.digit4_slider = ISliderBar(
            minimum=0, maximum=4, default=int(self.foil_data.naca_num[3])
        )
        self.digit5_slider = ISliderBar(
            minimum=0, maximum=9, default=int(self.foil_data.naca_num[4])
        )

        layout.addWidget(QLabel("Second NACA Digit"))
        layout.addWidget(self.digit2_slider)
        layout.addWidget(QLabel("Third NACA Digit"))
        layout.addWidget(self.digit3_slider)
        layout.addWidget(QLabel("Fourth NACA Digit"))
        layout.addWidget(self.digit4_slider)
        layout.addWidget(QLabel("Fifth NACA Digit"))
        layout.addWidget(self.digit5_slider)

        self.re_start_input = QLineEdit()
        self.re_start_input.setPlaceholderText(
            f"Re start (default: {self.foil_data.reynolds_num_start})"
        )

        self.re_end_input = QLineEdit()
        self.re_end_input.setPlaceholderText(
            f"Re end (default: {self.foil_data.reynolds_num_stop})"
        )

        self.re_step_input = QLineEdit()
        self.re_step_input.setPlaceholderText(
            f"Re step (default: {self.foil_data.reynolds_num_step})"
        )

        color_layout = QHBoxLayout()
        self.color_preview = QFrame()
        self.color_preview.setFixedSize(40, 40)
        self._update_color_preview()

        self.color_btn = QPushButton("PICK COLOR")
        self.color_btn.setFixedHeight(40)
        self.color_btn.setStyleSheet(BUTTON_STYLE)
        self.color_btn.clicked.connect(self.pick_color)

        color_layout.addWidget(self.color_preview)
        color_layout.addWidget(self.color_btn)

        layout.addLayout(color_layout)
        layout.addWidget(self.re_start_input)
        layout.addWidget(self.re_end_input)
        layout.addWidget(self.re_step_input)

        self.update_btn = QPushButton("UPDATE")
        self.update_btn.setFixedHeight(45)
        self.update_btn.setStyleSheet(BUTTON_STYLE)
        self.update_btn.clicked.connect(self.update_foil_data)

        layout.addWidget(self.update_btn)

    def _update_color_preview(self) -> None:
        self.color_preview.setStyleSheet(f"""
            QFrame {{
                background-color: {self.foil_data.color};
                border-radius: 10px;
                border: 1px solid rgba(255, 255, 255, 0.15);
            }}
        """)

    def pick_color(self) -> None:
        color = QColorDialog.getColor()
        if color.isValid():
            self.foil_data.color = color.name()
            self._update_color_preview()

    def update_foil_data(self) -> None:
        naca_num = (
            f"{self.digit1_slider.slider.value()}"
            f"{self.digit2_slider.slider.value()}"
            f"{self.digit3_slider.slider.value()}"
            f"{self.digit4_slider.slider.value()}"
            f"{self.digit5_slider.slider.value()}"
        )

        if not FoilUtils.check_naca_5(naca_num):
            QMessageBox.critical(
                self, "Invalid NACA Digits", "Please enter a valid NACA 5-digit number."
            )
            return

        re_values = parse_and_validate_reynolds_update(
            self,
            self.re_start_input.text(),
            self.re_end_input.text(),
            self.re_step_input.text(),
            self.foil_data.reynolds_num_start,
            self.foil_data.reynolds_num_stop,
            self.foil_data.reynolds_num_step,
        )
        if re_values is None:
            return

        self.foil_data.naca_num = naca_num
        self.foil_data.name = f"NACA {naca_num}"
        (
            self.foil_data.reynolds_num_start,
            self.foil_data.reynolds_num_stop,
            self.foil_data.reynolds_num_step,
        ) = re_values
        self.accept()


class UpdateAlphaBounds(QDialog):
    def __init__(self, airfoil_cards: list[AirfoilCard], card: AirfoilCard | None):
        super().__init__()
        self.airfoil_cards = airfoil_cards
        airfoil_cards_names = [c.name for c in self.airfoil_cards]

        if card is not None:
            self.card_index = airfoil_cards_names.index(card.name)
        else:
            self.card_index = 0

        foil_data = self.airfoil_cards[self.card_index].foil_data
        self.bounds: tuple[float, float, float] = (
            foil_data.alpha_num_start,
            foil_data.alpha_num_stop,
            foil_data.alpha_num_step,
        )

        self.setWindowTitle("Update Alpha Bounds For The Plots")
        self.resize(350, 300)
        self.setStyleSheet(DIALOG_STYLE)

        layout = QVBoxLayout(self)

        foil_selection_layout = QHBoxLayout()
        foil_selection_label = QLabel("SELECT THE AIRFOIL")
        foil_selection_label.setStyleSheet("""
            QLabel {
                color: white;
                font-size: 14px;
                font-weight: bold;
                background: transparent;
            }
        """)

        self.foil_selection_combo = QComboBox()
        self.foil_selection_combo.addItems(airfoil_cards_names)
        self.foil_selection_combo.setCurrentIndex(self.card_index)
        self.foil_selection_combo.setStyleSheet("""
            QComboBox {
                background-color: rgba(30, 30, 30, 0.75);
                color: white;
                border-radius: 10px;
                padding: 6px 10px;
                border: 1px solid rgba(255, 255, 255, 0.08);
            }
            QComboBox::drop-down {
                border: none;
                width: 24px;
            }
            QComboBox QAbstractItemView {
                background-color: #20252B;
                color: white;
                selection-background-color: rgba(255, 255, 255, 0.10);
                border-radius: 8px;
            }
        """)
        self.foil_selection_combo.currentIndexChanged.connect(self._on_foil_changed)

        foil_selection_layout.addWidget(foil_selection_label)
        foil_selection_layout.addWidget(self.foil_selection_combo)

        self.alpha_start_input = QLineEdit()
        self.alpha_end_input = QLineEdit()
        self.alpha_step_input = QLineEdit()
        self._sync_placeholders()

        self.update_btn = QPushButton("UPDATE")
        self.update_btn.setFixedHeight(45)
        self.update_btn.setStyleSheet(BUTTON_STYLE)
        self.update_btn.clicked.connect(self.update_alpha)

        layout.addLayout(foil_selection_layout)
        layout.addWidget(self.alpha_start_input)
        layout.addWidget(self.alpha_end_input)
        layout.addWidget(self.alpha_step_input)
        layout.addWidget(self.update_btn)

    def _sync_placeholders(self) -> None:
        self.alpha_start_input.setPlaceholderText(
            f"Enter the start alpha value (default: {self.bounds[0]})"
        )
        self.alpha_end_input.setPlaceholderText(
            f"Enter the end alpha value (default: {self.bounds[1]})"
        )
        self.alpha_step_input.setPlaceholderText(
            f"Enter the step value (default: {self.bounds[2]})"
        )

    def _on_foil_changed(self, index: int) -> None:
        self.card_index = index
        foil_data = self.airfoil_cards[index].foil_data
        self.bounds = (
            foil_data.alpha_num_start,
            foil_data.alpha_num_stop,
            foil_data.alpha_num_step,
        )
        self._sync_placeholders()

    def update_alpha(self) -> None:
        self.card_index = self.foil_selection_combo.currentIndex()

        try:
            alpha_start = (
                float(self.alpha_start_input.text().strip())
                if self.alpha_start_input.text().strip()
                else float(self.bounds[0])
            )
            alpha_end = (
                float(self.alpha_end_input.text().strip())
                if self.alpha_end_input.text().strip()
                else float(self.bounds[1])
            )
            alpha_step = (
                float(self.alpha_step_input.text().strip())
                if self.alpha_step_input.text().strip()
                else float(self.bounds[2])
            )
        except ValueError:
            QMessageBox.critical(
                self,
                "Invalid Alpha Bounds",
                "Alpha bounds and step must be valid numbers.",
            )
            return

        if alpha_end <= alpha_start or alpha_step <= 0:
            QMessageBox.critical(
                self, "Invalid Alpha Bounds", "The bounds for alpha are invalid."
            )
            return

        steps = ((alpha_end - alpha_start) / alpha_step) + 1
        if steps > standards.MAX_ALPHA_POINTS:
            QMessageBox.critical(
                self,
                "Too Many Alpha Points",
                f"The number of alpha points must not exceed the limit of {standards.MAX_ALPHA_POINTS}.",
            )
            return

        self.bounds = (alpha_start, alpha_end, alpha_step)
        self.update_info = (self.card_index, self.bounds)
        self.accept()
