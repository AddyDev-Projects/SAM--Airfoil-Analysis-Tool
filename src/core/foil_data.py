import re
import subprocess
import sys
import tempfile
from collections.abc import Callable
from pathlib import Path
from typing import Any

import numpy as np
from numpy.typing import NDArray

from src import standards
from src.core.collect_data import DataUtils


class FoilUtils:
    @staticmethod
    def generate_naca_4_foil_data(naca_num: str) -> tuple[float, float, float]:
        if len(naca_num) != 4 or not naca_num.isdigit():
            raise ValueError("Invalid NACA number")

        m = int(naca_num[0]) / 100
        p = int(naca_num[1]) / 10
        t = int(naca_num[2:]) / 100

        return m, p, t

    @staticmethod
    def generate_naca_5_foil_data(
        naca_num: str,
    ) -> tuple[bool, float, float, float, float]:
        if len(naca_num) != 5 or not naca_num.isdigit():
            raise ValueError("Invalid NACA 5-digit number")

        cl_digit = int(naca_num[0])
        p_digit = int(naca_num[1])
        reflex_digit = int(naca_num[2])
        t = int(naca_num[3:]) / 100
        is_reflex = reflex_digit == 1

        NACA5_NORMAL = {
            1: (0.0580, 361.4),
            2: (0.1260, 51.64),
            3: (0.2025, 15.957),
            4: (0.2900, 6.643),
            5: (0.3910, 3.230),
        }

        NACA5_REFLEX = {
            1: (0.1300, 51.99, 0.000764),
            2: (0.2170, 15.793, 0.00677),
            3: (0.3180, 6.520, 0.0303),
            4: (0.4410, 3.191, 0.1355),
            5: (0.5600, 1.939, 0.4370),
        }

        if is_reflex:
            if p_digit not in NACA5_REFLEX:
                raise ValueError("Unsupported reflex NACA 5 foil")
            m, k1, k2k1 = NACA5_REFLEX[p_digit]
        else:
            if p_digit not in NACA5_NORMAL:
                raise ValueError("Unsupported NACA 5 foil")
            m, k1 = NACA5_NORMAL[p_digit]
            k2k1 = 0.0

        k1 *= cl_digit / 2.0
        return is_reflex, m, k1, k2k1, t

    @staticmethod
    def generate_x(num: int = 100) -> NDArray[np.float64]:
        b = np.linspace(0, np.pi, num)
        return (1 - np.cos(b)) / 2

    @staticmethod
    def generate_thickness(x: NDArray[np.float64], t: float) -> NDArray[np.float64]:
        return (
            5
            * t
            * (
                0.2969 * np.sqrt(x)
                - 0.1260 * x
                - 0.3516 * x**2
                + 0.2843 * x**3
                - 0.1015 * x**4
            )
        )

    @staticmethod
    def camber_line_naca_4(
        x: NDArray[np.float64], m: float, p: float
    ) -> NDArray[np.float64]:
        zc = np.zeros_like(x)
        if m == 0 or p == 0:
            return zc

        for i in range(len(x)):
            if x[i] < p:
                zc[i] = (m / p**2) * (2 * p * x[i] - x[i] ** 2)
            else:
                zc[i] = (m / (1 - p) ** 2) * ((1 - 2 * p) + 2 * p * x[i] - x[i] ** 2)

        return zc

    @staticmethod
    def camber_slope_naca_4(
        x: NDArray[np.float64], m: float, p: float
    ) -> NDArray[np.float64]:
        dzdx = np.zeros_like(x)
        if m == 0 or p == 0:
            return dzdx

        for i in range(len(x)):
            if x[i] < p:
                dzdx[i] = (2 * m / p**2) * (p - x[i])
            else:
                dzdx[i] = (2 * m / (1 - p) ** 2) * (p - x[i])

        return dzdx

    @staticmethod
    def camber_line_naca_5(
        x: NDArray[np.float64],
        m: float,
        k1: float,
        reflex: bool = False,
        k2k1: float = 0.0,
    ) -> NDArray[np.float64]:
        zc = np.zeros_like(x)

        for i in range(len(x)):
            if not reflex:
                if x[i] < m:
                    zc[i] = (k1 / 6) * (
                        x[i] ** 3 - 3 * m * x[i] ** 2 + m**2 * (3 - m) * x[i]
                    )
                else:
                    zc[i] = (k1 / 6) * m**3 * (1 - x[i])
            else:
                if x[i] < m:
                    zc[i] = (k1 / 6) * (
                        (x[i] - m) ** 3
                        - k2k1 * (1 - m) ** 3 * x[i]
                        - m**3 * x[i]
                        + m**3
                    )
                else:
                    zc[i] = (k1 / 6) * (
                        k2k1 * (x[i] - m) ** 3
                        - k2k1 * (1 - m) ** 3 * x[i]
                        - m**3 * x[i]
                        + m**3
                    )

        return zc

    @staticmethod
    def camber_slope_naca_5(
        x: NDArray[np.float64],
        m: float,
        k1: float,
        reflex: bool = False,
        k2k1: float = 0.0,
    ) -> NDArray[np.float64]:
        dzdx = np.zeros_like(x)

        for i in range(len(x)):
            if not reflex:
                if x[i] < m:
                    dzdx[i] = (k1 / 6) * (3 * x[i] ** 2 - 6 * m * x[i] + m**2 * (3 - m))
                else:
                    dzdx[i] = -(k1 / 6) * m**3
            else:
                if x[i] < m:
                    dzdx[i] = (k1 / 6) * (
                        3 * (x[i] - m) ** 2 - k2k1 * (1 - m) ** 3 - m**3
                    )
                else:
                    dzdx[i] = (k1 / 6) * (
                        3 * k2k1 * (x[i] - m) ** 2 - k2k1 * (1 - m) ** 3 - m**3
                    )

        return dzdx

    @staticmethod
    def airfoil_coordinates(
        x: NDArray[np.float64],
        yt: NDArray[np.float64],
        zc: NDArray[np.float64],
        dzdx: NDArray[np.float64],
    ) -> tuple[
        NDArray[np.float64],
        NDArray[np.float64],
        NDArray[np.float64],
        NDArray[np.float64],
    ]:
        theta = np.arctan(dzdx)

        xu = np.clip(x - yt * np.sin(theta), 0, 1)
        yu = zc + yt * np.cos(theta)
        xl = np.clip(x + yt * np.sin(theta), 0, 1)
        yl = zc - yt * np.cos(theta)

        return xu, yu, xl, yl

    @staticmethod
    def load_airfoil_dat(
        file_path: str,
    ) -> tuple[
        NDArray[np.float64],
        NDArray[np.float64],
        NDArray[np.float64],
        NDArray[np.float64],
    ]:
        coords_list = []

        with open(file_path, "r") as file:
            lines = file.readlines()[1:]

            for line in lines:
                parts = line.strip().split()
                if len(parts) != 2:
                    continue
                x_1, y_1 = map(float, parts)
                coords_list.append((x_1, y_1))

        coords: NDArray[np.float64] = np.array(coords_list)
        x: NDArray[np.float64] = coords[:, 0]
        y: NDArray[np.float64] = coords[:, 1]

        min_x = np.min(x)
        le_candidates = np.where(np.isclose(x, min_x, atol=1e-9))[0]
        le_index = int(le_candidates[np.argmin(np.abs(y[le_candidates]))])

        xu: NDArray[np.float64] = x[: le_index + 1][::-1]
        yu: NDArray[np.float64] = y[: le_index + 1][::-1]
        xl: NDArray[np.float64] = x[le_index:]
        yl: NDArray[np.float64] = y[le_index:]

        return xu, yu, xl, yl

    @staticmethod
    def save_airfoil(
        run_dir: Path | str,
        xu: NDArray[np.float64],
        yu: NDArray[np.float64],
        xl: NDArray[np.float64],
        yl: NDArray[np.float64],
    ) -> Path:
        run_dir = Path(run_dir)
        dat_path = run_dir / "foil.dat"

        with open(dat_path, "w") as file:
            file.write("foil\n")
            file.writelines(
                f"{xu[i]:.6f} {yu[i]:.6f}\n" for i in range(len(xu) - 1, -1, -1)
            )
            file.writelines(f"{xl[i]:.6f} {yl[i]:.6f}\n" for i in range(1, len(xl)))

        return dat_path

    @staticmethod
    def run_xfoil(
        run_dir: Path | str,
        Re: int = 100000,
        start_alpha: float = -5,
        end_alpha: float = 15,
        step_alpha: float = 1,
    ) -> str | None:
        run_dir = Path(run_dir)

        commands = f"""
LOAD foil.dat
PANE
OPER
VISC {Re}
ITER 100
PACC
polar{Re}.txt

ASEQ {start_alpha} {end_alpha} {step_alpha}
QUIT
"""
        try:
            startupinfo = None
            if sys.platform == "win32":
                startupinfo = subprocess.STARTUPINFO()
                startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW

            creationflags = (
                subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
            )

            process = subprocess.Popen(
                [str(standards.XFOIL_EXE)],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                startupinfo=startupinfo,
                creationflags=creationflags,
                cwd=run_dir,
            )
            output, _ = process.communicate(input=commands, timeout=10)
            return output

        except subprocess.TimeoutExpired:
            process.kill()
            return None

    @staticmethod
    def check_naca_4(naca_num: str) -> bool:
        if len(naca_num) != 4 or not naca_num.isdigit():
            return False

        m = int(naca_num[0])
        p = int(naca_num[1])
        t = int(naca_num[2:])

        if not (1 <= t <= 40):
            return False
        # Symmetric foil (00xx) must have m == 0 and p == 0; cambered foils require p in 1..9
        if m == 0:
            return p == 0
        return 1 <= p <= 9

    @staticmethod
    def check_naca_5(naca_num: str) -> bool:
        if len(naca_num) != 5 or not naca_num.isdigit():
            return False

        return (
            1 <= int(naca_num[0]) <= 6
            and 1 <= int(naca_num[1]) <= 5
            and int(naca_num[2]) in (0, 1)
            and 1 <= int(naca_num[3:]) <= 40
        )


class AirFoil:
    def __init__(
        self,
        name: str,
        reynolds_num_start: float,
        reynolds_num_stop: float,
        reynolds_num_step: float,
        color: str,
        alpha_num_start: float = -10,
        alpha_num_stop: float = 20,
        alpha_num_step: float = 1,
        file_path: str | None = None,
    ):
        self.name = name
        self.reynolds_num_start = reynolds_num_start
        self.reynolds_num_stop = reynolds_num_stop
        self.reynolds_num_step = reynolds_num_step
        self.alpha_num_start = alpha_num_start
        self.alpha_num_stop = alpha_num_stop
        self.alpha_num_step = alpha_num_step
        self.color = color
        self.type = standards.CUSTOM_AIRFOIL
        self.foil_data_path = file_path

        if file_path is not None:
            self.xu, self.yu, self.xl, self.yl = FoilUtils.load_airfoil_dat(file_path)

    def set_coordinates(
        self,
        xu: NDArray[np.float64],
        yu: NDArray[np.float64],
        xl: NDArray[np.float64],
        yl: NDArray[np.float64],
    ) -> None:
        self.xu = xu
        self.yu = yu
        self.xl = xl
        self.yl = yl

    def is_standard_foil(self) -> bool:
        return False

    def is_almost_same(self, other: "AirFoil") -> bool:
        attrs = (
            "name",
            "reynolds_num_start",
            "reynolds_num_stop",
            "reynolds_num_step",
            "alpha_num_start",
            "alpha_num_stop",
            "alpha_num_step",
        )
        return all(getattr(self, attr) == getattr(other, attr) for attr in attrs)

    def refresh_coordinates(self) -> None:
        """Hook for parametric airfoils to recompute coordinates from parameters."""

    def run_xfoil_model(
        self, callback_func: Callable[[int], Any]
    ) -> tuple[
        list[NDArray[np.float64]],
        list[NDArray[np.float64]],
        list[NDArray[np.float64]],
        list[NDArray[np.float64]],
        list[float],
        "AirFoil",
    ]:
        self.refresh_coordinates()

        alpha: list[NDArray[np.float64]] = []
        cl: list[NDArray[np.float64]] = []
        cd: list[NDArray[np.float64]] = []
        cm: list[NDArray[np.float64]] = []
        failed_re: list[float] = []

        safe_name = re.sub(r"[^A-Za-z0-9_-]", "_", self.name) or "airfoil"
        re_values = range(
            int(self.reynolds_num_start),
            int(self.reynolds_num_stop) + 1,
            int(self.reynolds_num_step),
        )

        with tempfile.TemporaryDirectory(prefix=f"{safe_name}_") as tmp_dir:
            run_dir = Path(tmp_dir)
            FoilUtils.save_airfoil(run_dir, self.xu, self.yu, self.xl, self.yl)

            for i, re_val in enumerate(re_values, start=1):
                res = FoilUtils.run_xfoil(
                    run_dir,
                    Re=re_val,
                    start_alpha=self.alpha_num_start,
                    end_alpha=self.alpha_num_stop,
                    step_alpha=self.alpha_num_step,
                )
                polar_path = run_dir / f"polar{re_val}.txt"

                if res is None or not polar_path.exists():
                    failed_re.append(float(re_val))
                else:
                    a_i, cl_i, cd_i, cm_i = DataUtils.parse_file(str(polar_path))
                    if len(a_i) == 0:
                        failed_re.append(float(re_val))
                    else:
                        alpha.append(a_i)
                        cl.append(cl_i)
                        cd.append(cd_i)
                        cm.append(cm_i)

                callback_func(i)

        return alpha, cl, cd, cm, failed_re, self


class NACA_4_Standard_AirFoil(AirFoil):
    def __init__(
        self,
        num: str,
        reynolds_num_start: float,
        reynolds_num_stop: float,
        reynolds_num_step: float,
        color: str,
        alpha_num_start: float = -10,
        alpha_num_stop: float = 20,
        alpha_num_step: float = 1,
    ):
        super().__init__(
            f"NACA {num}",
            reynolds_num_start,
            reynolds_num_stop,
            reynolds_num_step,
            color,
            alpha_num_start,
            alpha_num_stop,
            alpha_num_step,
        )
        self.naca_num: str = num
        self.type = standards.NACA_4_AIRFOIL
        self.refresh_coordinates()

    def is_standard_foil(self) -> bool:
        return True

    def refresh_coordinates(self) -> None:
        m, p, t = FoilUtils.generate_naca_4_foil_data(self.naca_num)
        x = FoilUtils.generate_x()
        y = FoilUtils.generate_thickness(x, t)
        zc = FoilUtils.camber_line_naca_4(x, m, p)
        dzdx = FoilUtils.camber_slope_naca_4(x, m, p)
        self.xu, self.yu, self.xl, self.yl = FoilUtils.airfoil_coordinates(
            x, y, zc, dzdx
        )


class NACA_5_Standard_Airfoil(AirFoil):
    def __init__(
        self,
        num: str,
        reynolds_num_start: float,
        reynolds_num_stop: float,
        reynolds_num_step: float,
        color: str,
        alpha_num_start: float = -10,
        alpha_num_stop: float = 20,
        alpha_num_step: float = 1,
    ):
        super().__init__(
            f"NACA {num}",
            reynolds_num_start,
            reynolds_num_stop,
            reynolds_num_step,
            color,
            alpha_num_start,
            alpha_num_stop,
            alpha_num_step,
        )
        self.naca_num: str = num
        self.type = standards.NACA_5_AIRFOIL
        self.refresh_coordinates()

    def is_standard_foil(self) -> bool:
        return True

    def refresh_coordinates(self) -> None:
        is_reflex, m, k1, k2k1, t = FoilUtils.generate_naca_5_foil_data(self.naca_num)
        x = FoilUtils.generate_x()
        y = FoilUtils.generate_thickness(x, t)
        zc = FoilUtils.camber_line_naca_5(x, m, k1, is_reflex, k2k1)
        dzdx = FoilUtils.camber_slope_naca_5(x, m, k1, is_reflex, k2k1)
        self.xu, self.yu, self.xl, self.yl = FoilUtils.airfoil_coordinates(
            x, y, zc, dzdx
        )
