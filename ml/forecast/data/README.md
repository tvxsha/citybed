# Forecast data

**`qld_ed_busyness.csv`** (real): how busy Queensland public emergency departments usually are, by weekday and hour.

> Queensland Health, Queensland Government, Hospital Performance, sourced 15 December 2026, https://www.data.qld.gov.au/dataset/hospital-performance, licensed under CC BY 4.0.

Copy downloaded from https://zenodo.org/records/25255356. The values are unchanged; only the file name is ours. The source does not give the unit, so we only use the pattern (busier or quieter than average).

**`bed_history.csv`** (made up): created by `python -m ml.forecast.dummy_data`. It is not on GitHub because anyone can create it again.