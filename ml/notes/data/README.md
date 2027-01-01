# Notes data

## Training
**`korea_train.csv`** (real): 660 complaints from one Korean emergency department.

**`sample.csv`** (made up): 239 dispatcher notes. They fill the gaps in the real data, mainly newborn and burns cases.

## Test only (never train on these)
**`korea_test.csv`** (real): 577 complaints from a different Korean hospital.

**`mimic_test.csv`** (real): 137 complaints from a US hospital.

**`our_test.csv`** (made up): 72 dispatcher notes.

## Sources
**Korean data**
- Moon S-H, Shim JL, Park K-S, Park C-S (2019). Triage accuracy and causes of mistriage using the Korean Triage and Acuity Scale. PLoS ONE 14(9): e0216972. https://doi.org/10.1371/journal.pone.0216972
- Licence: CC BY 4.0. `korea_raw.xlsx` is their S1 Appendix, unchanged.
- We changed it with `python -m ml.notes.prepare_korea`: kept the complaints in English letters, left out mental health cases (we have no type for them), and worked out the emergency type from the final diagnosis.
- `severity` is the level chosen by the study's experts: 1 is 1, 2 is 2, and 3 to 5 become 3.

**MIMIC data**
- Johnson, A., Bulgarelli, L., Pollard, T., Celi, L. A., Horng, S., & Mark, R. (2023). MIMIC-IV-ED Demo (version 2.2). PhysioNet. https://doi.org/10.13026/jzz5-vs76
- Licence: Open Data Commons Open Database License v1.0 (ODbL). `mimic_test.csv` is shared under the same licence.
- We changed it: kept only the complaint and acuity, left out visits with no score and complaints with no clear type, and added `capability` ourselves.
- `severity` uses the hospital's acuity score in the same way as above.