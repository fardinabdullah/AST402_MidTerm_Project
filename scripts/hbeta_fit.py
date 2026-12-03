"""Compare the observed H-beta line with PHOENIX models in a common frame.

The observed ELODIE spectrum uses air wavelengths measured from the moving
Earth. The PHOENIX models use vacuum wavelengths in the star's rest frame.
Both must be brought together before a chi-square comparison means anything.
"""

import numpy as np
from scipy.ndimage import gaussian_filter1d

C_KMS = 299792.458
HBETA_AIR = 4861.35
FIT_WINDOW = (4820.0, 4900.0)
LINE_REGION = (4840.0, 4880.0)
FWHM_TO_SIGMA = 1 / (2 * np.sqrt(2 * np.log(2)))


def vacuum_to_air(wavelength):
    """Convert vacuum wavelengths in angstroms to air (Morton 2000)."""
    wavelength = np.asarray(wavelength, dtype=float)
    s2 = (1e4 / wavelength) ** 2
    n = 1 + 8.34254e-5 + 2.406147e-2 / (130 - s2) + 1.5998e-4 / (38.9 - s2)
    return wavelength / n


def to_rest_frame(wavelength, star_velocity, earth_velocity=0.0):
    """Shift observed wavelengths to the star's rest frame.

    Velocities are in km/s. `star_velocity` is the heliocentric radial
    velocity, positive when receding. `earth_velocity` is the Earth's velocity
    towards the star, which the ELODIE header stores as BERV.
    """
    return np.asarray(wavelength) / (1 + (star_velocity - earth_velocity) / C_KMS)


def broaden(wavelength, flux, resolving_power):
    """Smooth a model to the instrument's resolution. Needs an even grid."""
    step = np.median(np.diff(wavelength))
    sigma = HBETA_AIR / resolving_power * FWHM_TO_SIGMA
    return gaussian_filter1d(flux, sigma / step)


def normalise(wavelength, flux):
    """Divide by the median flux of the fit window outside the line."""
    inside = (wavelength >= FIT_WINDOW[0]) & (wavelength <= FIT_WINDOW[1])
    line = (wavelength >= LINE_REGION[0]) & (wavelength <= LINE_REGION[1])
    return flux / np.median(flux[inside & ~line])


def chi_square_grid(obs_wave, obs_flux, model_wave, model_fluxes,
                    resolving_power=None, normalise_observed=True, sigma=0.01):
    """Return chi-square for every model over the fit window."""
    keep = (obs_wave >= FIT_WINDOW[0]) & (obs_wave <= FIT_WINDOW[1])
    x, y = obs_wave[keep], obs_flux[keep]
    if normalise_observed:
        y = normalise(x, y)

    chi2 = []
    for flux in model_fluxes:
        if resolving_power:
            flux = broaden(model_wave, flux, resolving_power)
        model = np.interp(x, model_wave, normalise(model_wave, flux))
        chi2.append(np.sum(((y - model) / sigma) ** 2))
    return np.array(chi2)


def parabola_minimum(x, y):
    """Locate the minimum from the lowest grid point and its two neighbours.

    Returns None when the lowest point is at the edge of the grid, because the
    minimum is then not bracketed.
    """
    i = int(np.argmin(y))
    if i in (0, len(x) - 1):
        return None
    a, b, _ = np.polyfit(x[i - 1:i + 2], y[i - 1:i + 2], 2)
    return -b / (2 * a)
