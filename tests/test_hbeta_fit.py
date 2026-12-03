import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import hbeta_fit as hf


def test_vacuum_to_air_matches_known_hydrogen_lines():
    # H-beta and H-alpha, vacuum and air wavelengths from NIST
    assert hf.vacuum_to_air(4862.69) == pytest.approx(4861.33, abs=0.02)
    assert hf.vacuum_to_air(6564.61) == pytest.approx(6562.80, abs=0.02)


def test_receding_star_is_shifted_back_to_blue():
    assert hf.to_rest_frame(5000.0, 30.0) < 5000.0


def test_earth_moving_with_the_star_cancels_the_shift():
    assert hf.to_rest_frame(5000.0, 12.0, 12.0) == pytest.approx(5000.0)


def test_broadening_keeps_line_area_and_makes_it_shallower():
    wave = np.arange(4850, 4873, 0.006)
    flux = 1 - 0.8 * np.exp(-0.5 * ((wave - 4861.35) / 0.03) ** 2)
    smooth = hf.broaden(wave, flux, 36800)
    assert (1 - smooth).sum() == pytest.approx((1 - flux).sum(), rel=1e-3)
    assert smooth.min() > flux.min()


def test_parabola_minimum():
    x = np.array([1.0, 2.0, 3.0, 4.0])
    assert hf.parabola_minimum(x, (x - 2.3) ** 2) == pytest.approx(2.3)
    assert hf.parabola_minimum(x, x) is None


def load():
    grid = np.load(ROOT / "data/PHOENIX/hbeta_window_grid.npz")
    obs = np.loadtxt(ROOT / "data/observed/ELODIE/HD146233_Hbeta_normalized.txt").T
    return grid, obs


def test_original_result_is_reproduced():
    grid, (wave, flux) = load()
    chi2 = hf.chi_square_grid(wave, flux, grid["wavelength_vacuum"], grid["flux"],
                              normalise_observed=False)
    assert tuple(grid["params"][chi2.argmin()]) == (7000, 5.0, -0.5)
    assert chi2.min() == pytest.approx(443176.457, rel=1e-5)


def test_corrected_fit_finds_a_sun_like_star():
    grid, (wave, flux) = load()
    chi2 = hf.chi_square_grid(
        hf.to_rest_frame(wave, 11.764, 22.9948463), flux,
        hf.vacuum_to_air(grid["wavelength_vacuum"]), grid["flux"], 36800)
    teff, _, feh = grid["params"][chi2.argmin()]
    assert (teff, feh) == (6000, 0.0)
