from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

import numpy as np
from matplotlib.lines import Line2D
from numpy.typing import NDArray
from PyQt6.QtCore import QObject, pyqtSignal


class Worker(QObject):
    finished = pyqtSignal(object)
    progress = pyqtSignal(int)
    error = pyqtSignal(str)

    def __init__(self, fn: Callable[..., Any], *args: Any, **kwargs: Any):
        super().__init__()
        self.fn = fn
        self.args = args
        self.kwargs = kwargs

    def run(self) -> None:
        try:
            result = self.fn(
                *self.args, callback_func=self.progress.emit, **self.kwargs
            )
            self.finished.emit(result)
        except Exception as e:  # noqa: BLE001
            self.error.emit(str(e))


@dataclass
class PlotBlock:
    xplots: list[NDArray[np.float64]]
    yplots: list[NDArray[np.float64]]
    lines: list[Line2D] = field(default_factory=list)
    hidden: bool = False


@dataclass
class PlotData:
    plot_blocks: list[PlotBlock] = field(default_factory=list)
    colors: list[str] = field(default_factory=list)
    legend: list[str] = field(default_factory=list)
    title: str = ""
    xlabel: str = ""
    ylabel: str = ""
    equal_aspect: bool = False
