import numpy as np
import pytest

from src.core.collect_data import DataUtils


def test_parse_valid_and_merged_polar(tmp_path) -> None:
    polar_content = """
       XFOIL         Version 6.99

  Calculated polar for: foil

  1 1 Reynolds number fixed          Mach number fixed

  xtrf =   1.000 (top)        1.000 (bottom)
  Mach =   0.000     Re =     0.100 e 6     Ncrit =   9.000

   alpha    CL        CD       CDp       CM     Top_Xtr  Bot_Xtr
  ------ -------- --------- --------- -------- -------- --------
  -2.000   0.0210   0.00612   0.00145  -0.0521   0.7812   0.4510
   4.000   0.6845   0.00740   0.00231  -0.0489   0.4120   0.9850
  16.000   1.1420   0.04512-0.12840   -0.0912   0.0510   1.0000
"""
    polar_file = tmp_path / "polar100000.txt"
    polar_file.write_text(polar_content)

    alpha, cl, cd, cm = DataUtils.parse_file(polar_file)

    assert np.allclose(alpha, [-2.0, 4.0, 16.0])
    assert np.allclose(cl, [0.0210, 0.6845, 1.1420])
    assert np.allclose(cd, [0.00612, 0.00740, 0.04512])
    assert np.allclose(cm, [-0.0521, -0.0489, -0.0912])


def test_parse_missing_file_raises(tmp_path) -> None:
    with pytest.raises(FileNotFoundError):
        DataUtils.parse_file(tmp_path / "does_not_exist.txt")
