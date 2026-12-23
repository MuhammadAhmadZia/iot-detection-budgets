# Attack-specific model size and energy budgets for IoT intrusion detection

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25564813.svg)](https://doi.org/10.5281/zenodo.25564813)

Code, data samples, result tables and energy measurements for the paper
"Attack-Specific Model Size and Energy Budgets for IoT Intrusion Detection" by Ayesha Rafique,
Muhammad Ahmad Zia, Habib-ur-Rahman and Syeda Mariam Muzammal.

The study asks how small a LightGBM detector can be for each of 19 IoT attack types mapped to MITRE ATT&CK.
The *detection budget* of an attack is the smallest of 45 model sizes whose validation F1 is within 0.01 of the best.

## Contents

| Folder | What it holds |
|---|---|
| `notebooks/01_sample_and_pilot.ipynb` | Samples CIC IIoT 2025 from IoT-PRISM. It also holds the pilot runs at tactic level, which the paper does not report. |
| `notebooks/02_full_study.ipynb` | The full study: sweep, budgets, transfer, traffic history and deployment schemes. It reads the CIC IIoT 2025 sample of notebook 01. |
| `data/` | The sampled flow records of the three testbeds |
| `results/` | The result tables behind the paper's tables and figures |
| `energy/energy_linux_v4.py` | Energy of the detectors in the LightGBM library, from the RAPL counters |
| `energy/energy_compiled_v5.py` | Energy of the same detectors compiled to C |
| `energy/energy_export_v4.zip` | The exported models and 2,000 test rows per testbed that both scripts read |
| `energy/results_library/` | Every measurement and the summary of the library run on an Intel Core i5-8500 |
| `energy/results_compiled/` | Every measurement and the summary of the compiled run on the same machine |
| `figures/` | The figures and the script that draws them |

In the code and tables, *technique* means attack type, *knee* means the budget detector and *ceiling* means the best detector.
`L0 record`, `L1` and `L2 +10s` are the three history levels.

## Reproduce

**Figures** (seconds):

```
pip install -r requirements.txt
python figures/make_figures.py results figures
```

**Full study** (about 2 to 3 hours on a free Colab CPU runtime): run notebook 01, then notebook 02, from the same Google account.
Both save to `MyDrive/ayesha_detection_budget/` and continue where they stopped if Colab disconnects.
To skip notebook 01, put the two `pool_CIC-IIoT-2025` files from `data/` into `MyDrive/ayesha_detection_budget/smoke_v2/data/`.

**Energy** (about 30 minutes each, on a Linux machine with an Intel processor):

```
cd energy
unzip energy_export_v4.zip
sudo python energy_linux_v4.py
sudo python energy_compiled_v5.py     # needs gcc
```

Without `sudo` the scripts measure time only.

## Which run wrote the tables

The study was run on Google Colab (LightGBM 4.6.0, scikit-learn 1.6.1) and again on a second machine (LightGBM 4.7.0, scikit-learn 1.9.1).
Both runs gave the same budgets and test scores. The files in `results/` come from the second run, whose environment is in `results/env.json`.
Prediction times in `results/cost.csv` belong to that machine and are not used in the paper.
`energy_types.csv` and `energy_schemes.csv` are extracted from `energy/results_library/`, and the two `energy_compiled_*.csv` files from `energy/results_compiled/`.
In `energy_schemes.csv` the mode `single row` is the library called once per flow.

## Data source and licenses

The flow records come from IoT-PRISM release 1.3 by H. N. Noura and O. Salman (https://doi.org/10.5281/zenodo.24382005, CC BY 4.0),
which rebuilds CICIoT2023, CIC IIoT 2025 and CICIoMT2024 of the Canadian Institute for Cybersecurity.
The files in `data/` and the test rows in `energy/energy_export_v4.zip` are samples of that release, reduced and relabeled by attack type.

The code is under the MIT License. The data samples, result tables and figures are under CC BY 4.0.
