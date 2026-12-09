import re
from pathlib import Path

import numpy as np
from numpy.typing import NDArray

_FLOAT_PATTERN = re.compile(r"[+-]?\d+(?:\.\d*)?(?:[eE][+-]?\d+)?")


class DataUtils:
    @staticmethod
    def parse_file(
        file_path: Path | str,
    ) -> tuple[
        NDArray[np.float64],
        NDArray[np.float64],
        NDArray[np.float64],
        NDArray[np.float64],
    ]:
        path = Path(file_path)
        if not path.is_file():
            raise FileNotFoundError(f"Polar file not found: {path}")

        alpha: list[float] = []
        cl: list[float] = []
        cd: list[float] = []
        cm: list[float] = []

        alpha_idx = 0
        cl_idx = 1
        cd_idx = 2
        cm_idx = 4
        indexes_found = False

        with open(path, "r") as file:
            for line in file:
                parts = line.lower().split()
                if not parts:
                    continue

                if "alpha" in parts:
                    try:
                        alpha_idx = parts.index("alpha")
                        cl_idx = parts.index("cl")
                        cd_idx = parts.index("cd")
                        cm_idx = parts.index("cm")
                    except ValueError as exc:
                        raise ValueError(
                            "Alpha, Cl, Cd, and Cm are required columns in the file"
                        ) from exc
                    indexes_found = True
                    continue

                if not indexes_found or parts[0].startswith("---"):
                    continue

                nums = _FLOAT_PATTERN.findall(line)
                required_cols = max(alpha_idx, cl_idx, cd_idx, cm_idx) + 1
                if len(nums) < required_cols:
                    continue

                alpha.append(float(nums[alpha_idx]))
                cl.append(float(nums[cl_idx]))
                cd.append(float(nums[cd_idx]))
                cm.append(float(nums[cm_idx]))

        return (
            np.array(alpha, dtype=np.float64),
            np.array(cl, dtype=np.float64),
            np.array(cd, dtype=np.float64),
            np.array(cm, dtype=np.float64),
        )
