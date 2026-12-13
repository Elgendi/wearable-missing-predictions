# The clinical consequences of missing predictions in wearable digital medicine

Reproducible analysis of scoring coverage and simulated referral decisions. The outcome is measured HbA1c at examination. This cross-sectional analysis does not predict future diabetes. The separate 800-person cohort is synthetic.

## Reproduction
Run from the repository root with Python 3.11 or 3.12 and a fresh virtual environment.

    python -m pip install -r requirements.txt
    python source/robustness.py
    python source/figure.py

The first command after installation runs audit.py and downloads ten public [NHANES](https://wwwn.cdc.gov/nchs/nhanes/) files to source/data. For offline use, pass the folder holding the XPT files as an argument to robustness.py. Use DEMO, DIQ, GHB, PAXDAY and BMX for cycles G and H. SHA256 values appear in source/log.txt. The figure uses Liberation Sans.

## Output guide
- Table 1 uses source/records.csv and source/routes.csv. The last probability column is an auxiliary shifted score unused in this comparison.
- Tables 2 and 3 use source/results.csv. Filter t to 0.20 and days to 4 for Table 3. Net benefit is per person.
- Sensitivity estimates in source/checks.csv are per 1,000 with approximate paired jackknife intervals.
- Figure 1 is in figures/coverage.pdf and source/Figure1.png. Panel a uses the two constructed counts. Panels b and c use NHANES aggregate estimates.

The scripts retrieve public files from CDC. No individual NHANES records are distributed here. Do not commit downloaded files.
