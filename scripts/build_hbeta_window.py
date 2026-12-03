"""Cut the H-beta region out of the full PHOENIX grid.

Reads data/PHOENIX/final_grid (about 650 MB) and writes
data/PHOENIX/hbeta_window_grid.npz, which is all notebook 07 needs.
"""

import re
from pathlib import Path

import numpy as np
from astropy.io import fits

PHOENIX = Path(__file__).resolve().parents[1] / "data" / "PHOENIX"


def main():
    wave = fits.getdata(PHOENIX / "raw" / "WAVE_PHOENIX-ACES-AGSS-COND-2011.fits")
    keep = (wave >= 4815) & (wave <= 4905)
    files = sorted((PHOENIX / "final_grid").glob("*.fits"))
    params = [
        [float(v) for v in re.search(r"lte(\d+)-(\d+\.\d+)([+-]\d+\.\d)", f.name).groups()]
        for f in files
    ]
    flux = np.array([fits.getdata(f)[keep] for f in files], dtype=np.float32)
    np.savez_compressed(
        PHOENIX / "hbeta_window_grid.npz",
        wavelength_vacuum=wave[keep].astype(float), flux=flux, params=np.array(params),
    )
    print(f"Saved {len(files)} models with {keep.sum()} wavelength points each")


if __name__ == "__main__":
    main()
