import numpy as np
import pytest

from src.core.foil_data import (
    AirFoil,
    FoilUtils,
    NACA_4_Standard_AirFoil,
    NACA_5_Standard_Airfoil,
)


def test_check_naca_4() -> None:
    assert FoilUtils.check_naca_4("2412") is True
    assert FoilUtils.check_naca_4("0012") is True
    assert FoilUtils.check_naca_4("0412") is False
    assert FoilUtils.check_naca_4("2012") is False
    assert FoilUtils.check_naca_4("2400") is False
    assert FoilUtils.check_naca_4("2450") is False
    assert FoilUtils.check_naca_4("241") is False
    assert FoilUtils.check_naca_4("abcd") is False


def test_check_naca_5() -> None:
    assert FoilUtils.check_naca_5("23012") is True
    assert FoilUtils.check_naca_5("23112") is True
    assert FoilUtils.check_naca_5("63015") is True
    assert FoilUtils.check_naca_5("03012") is False
    assert FoilUtils.check_naca_5("26012") is False
    assert FoilUtils.check_naca_5("23212") is False
    assert FoilUtils.check_naca_5("23000") is False
    assert FoilUtils.check_naca_5("23045") is False


def test_naca_4_coordinates_symmetric_and_cambered() -> None:
    sym = NACA_4_Standard_AirFoil("0012", 100000, 100000, 10000, "#4CAF50")
    assert np.allclose(sym.yu, -sym.yl)
    assert np.min(sym.xu) >= 0.0
    assert np.max(sym.xu) <= 1.0

    cambered = NACA_4_Standard_AirFoil("2412", 100000, 100000, 10000, "#4CAF50")
    mid = len(cambered.xu) // 2
    assert cambered.yu[mid] > abs(cambered.yl[mid])


def test_naca_5_coordinates() -> None:
    foil = NACA_5_Standard_Airfoil("23012", 100000, 100000, 10000, "#4CAF50")
    assert len(foil.xu) == 100
    assert len(foil.xl) == 100
    assert np.all(foil.yu >= foil.yl)


def test_save_and_load_airfoil_dat_roundtrip(tmp_path) -> None:
    original = NACA_4_Standard_AirFoil("2412", 100000, 100000, 10000, "#4CAF50")
    dat_path = FoilUtils.save_airfoil(
        tmp_path, original.xu, original.yu, original.xl, original.yl
    )

    loaded = AirFoil(
        "Loaded 2412", 100000, 100000, 10000, "#2196F3", file_path=str(dat_path)
    )
    assert np.allclose(loaded.xu, original.xu, atol=1e-5)
    assert np.allclose(loaded.yu, original.yu, atol=1e-5)
    assert np.allclose(loaded.xl, original.xl, atol=1e-5)
    assert np.allclose(loaded.yl, original.yl, atol=1e-5)


def test_invalid_naca_raises() -> None:
    with pytest.raises(ValueError):
        FoilUtils.generate_naca_4_foil_data("12")
    with pytest.raises(ValueError):
        FoilUtils.generate_naca_5_foil_data("29012")
