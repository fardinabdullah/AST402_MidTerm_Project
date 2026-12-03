# Measuring a star's temperature from one hydrogen line

This project estimates the temperature, surface gravity and metallicity of 18 Scorpii (HD 146233), a near-twin of the Sun. It compares the star's observed Hβ absorption line with 108 PHOENIX model atmospheres.

![Observed spectrum and best model before and after the correction. Before, the lines are offset by about 1.5 angstroms. After, they line up.](plots/report_figures/wavelength_frame_correction.png)

## Result

| | Teff | log g | [Fe/H] |
|---|---:|---:|---:|
| First analysis (notebook 05) | 7000 K | 5.0 | -0.5 |
| **Corrected (notebook 07)** | **6000 K** | 5.0 (not constrained) | **0.0** |
| Literature | 5823 K | 4.44 | +0.04 |

The first analysis was 1177 K too hot. The main cause was a mismatch between the two sets of wavelengths:

- The observed spectrum uses air wavelengths. The models use vacuum wavelengths, which are 1.36 Å longer at Hβ.
- The observed spectrum was still in the telescope's frame, so it needed correcting for the Earth's motion (23.0 km/s) as well as the star's.

Correcting both, and matching the models to the instrument's resolution and normalisation, lowers χ² by a factor of 10.8. The temperature is now within one grid step (250 K) of the literature value.

Hβ barely constrains surface gravity in a star like this, so log g is not a measurement, and the radius and luminosity in notebook 06 should not be relied on. [Notebook 07](notebooks/07.wavelength-frame-correction.ipynb) covers the remaining uncertainties.

## Run the corrected analysis

The full repository is over 700 MB because it holds the PHOENIX spectra. Notebook 07 doesn't need them: it uses a 6 MB file with the Hβ region of all 108 models. These commands skip the large files:

```bash
git clone --filter=blob:none --no-checkout https://github.com/fardinabdullah/AST402_MidTerm_Project.git
cd AST402_MidTerm_Project
git sparse-checkout set --no-cone '/*' '!/data/PHOENIX/**/*.fits'
git checkout main

pip install numpy scipy pandas matplotlib astropy jupyter pytest
pytest
jupyter notebook notebooks/07.wavelength-frame-correction.ipynb
```

The tests check the air conversion against known hydrogen lines, reproduce the original 7000 K result, and confirm the corrected one.

## Notebooks

| Notebook | What it does |
|---|---|
| `01.setup-environment` | Sets up the Python environment |
| `02.observed-spectrum-acquisition` | Reads and normalises the ELODIE spectrum |
| `03.phoenix-grid-final` | Downloads and prepares the PHOENIX models |
| `04.Hβ_line_profile_fitting` | Fits Sérsic profiles and measures equivalent widths |
| `05.stellar-parameter-determination` | Original χ² fit and comparison with the literature |
| `06.physical-interpretation-discussion` | Radius, luminosity, H–R diagram and discussion |
| `07.wavelength-frame-correction` | Finds the error in the original fit and corrects it |

Notebooks 01 to 06 and the [report](reports/AST402_MidTerm_Report.pdf) are the original AST402 mid-term submission. Notebook 07, `scripts/` and `tests/` were added afterwards. To run notebooks 03 to 06, make a normal full clone and install `requirements.txt`.

## Model grid

| Parameter | Range | Step |
|---|---|---|
| Teff | 5000 to 7000 K | 250 K |
| log g | 3.5 to 5.0 | 0.5 |
| [Fe/H] | -0.5 to +0.5 | 0.5 |

That is 9 × 4 × 3 = 108 models. `scripts/build_hbeta_window.py` cuts the small Hβ file from the full grid.

## Data sources

- Observed spectrum: [ELODIE archive](http://atlas.obs-hp.fr/elodie/), Observatoire de Haute-Provence
- Models: [PHOENIX-ACES library](https://phoenix.astro.physik.uni-goettingen.de/), Göttingen
- Radial velocity: SIMBAD

## License

[MIT](LICENSE)
