# Computational materials analysis

Three compact Python utilities illustrating quantitative analysis of atomistic simulations and model predictions. These are newly prepared, AI-assisted demonstration implementations, not the original production scripts or data underlying any publication. All bundled example data are synthetic.

## Requirements

Python 3.10 or newer. No third-party dependencies. Run commands from this directory.

## Molecular diffusion

```bash
python diffusion.py examples/msd.csv --start 0 --stop 3 --dimension 3
```

Input: lag time in ps and ensemble-averaged MSD in Å². Fits a free-intercept line over an explicitly selected diffusive window using the Einstein relation D = slope/(2d). Conversion: 1 Å²/ps = 10⁻⁸ m²/s. Example expected D = 1 × 10⁻⁸ m²/s.

Use unwrapped molecular centre-of-mass trajectories when preparing molecular MSD, and address framework or system drift consistently. Select a genuinely diffusive regime; a high R² alone does not establish diffusion. Anisotropic transport requires component-specific analysis. The script does not compute trajectories, statistical uncertainty or finite-size corrections.

## Volumetric thermal expansion

```bash
python thermal_expansion.py examples/volumes.csv --start 300 --stop 400
```

Input: temperature in K and equilibrated average cell volume in Å³. Fits ln(V/V_ref) against T, estimating the effective volumetric expansion coefficient α_V = d ln(V)/dT in K⁻¹. Example expected α_V = −100 × 10⁻⁶ K⁻¹. Use a single structural phase and pressure, equilibrated averages, and separate fit windows across transitions. This is volumetric, not linear or directional expansion. Uncertainty requires independent sampling or block/replicate analysis.

## Energy and force prediction errors

```bash
python prediction_errors.py examples/energies.csv examples/forces.csv
```

Compares matched model and reference values, such as MLIP predictions against DFT labels. Computes MAE, RMSE and signed bias. Energy errors are normalized per atom and averaged equally across configurations (meV/atom). Force metrics pool individual Cartesian components (eV/Å), not vector norms. The examples give 10 meV/atom energy MAE and approximately 0.08165 eV/Å force RMSE.

Use consistent energy references, atom identities and ordering, coordinate conventions, and a genuinely held-out evaluation set. Matching by frame ID and zero-based atom index is required. This utility does not train or execute MACE or validate reference electronic structure settings.

## Validation

```bash
python -m unittest -v test_analysis
```

The tests use known analytical solutions and rejected invalid inputs. They establish basic correctness on synthetic inputs, not validation against research trajectories or real MLIP predictions.

## Research context

These utilities illustrate methods relevant to molecular transport in porous materials, framework thermal response, and evaluation of atomistic machine learning models. No unpublished project structures, trajectories, energies or credentials are included.
