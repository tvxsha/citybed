# CityBed Injury Notes Dataset — Sources and Methodology

## 1. Dataset overview

File: `notes.csv`

Total records: 274

| Capability | Records | Data source |
|---|---:|---|
| burns | 99 | Real NEISS records |
| trauma | 125 | Real NEISS records |
| neonatal | 50 | Synthetic examples |
| Total | 274 | Mixed dataset |

CSV columns:
- `text`: Injury or incident description.
- `capability`: Injury category.
- `severity`: Project severity label (1, 2, or 3).

## 2. Real data source

Source: U.S. Consumer Product Safety Commission (CPSC).

Dataset: National Electronic Injury Surveillance System (NEISS).

Official source:
https://www.cpsc.gov/Research--Statistics/NEISS-Injury-Data

Query Builder:
https://www.cpsc.gov/cgibin/NEISSQuery/home.aspx

Treatment years: 2021–2025.

Downloaded archives:
- NEISS_64360.zip — burn-related query.
- NEISS_64362.zip — other injury query.

The downloaded archives contain annual CSV files for 2021, 2022, 2023, 2024 and 2025.

The `Narr1` field was used as the incident description. `Diag` and `Diag2` were used to identify the relevant diagnosis category.

## 3. Burn records

A total of 125 burn records were initially sampled. After cleaning, 99 records remained.

NEISS diagnosis codes:

| Code | Category | Initial sample count |
|---|---|---:|
| 46 | Burns, electrical | 21 |
| 47 | Burns, not specified | 21 |
| 48 | Burns, scald | 21 |
| 49 | Burns, chemical | 21 |
| 51 | Burns, thermal | 21 |
| 73 | Burns, radiation | 20 |
| | Total | 125 |

Records were selected when a primary or secondary diagnosis matched one of the selected burn codes.

Capability label: `burns`.

Sampling seed: `20270101`.

## 4. Other injury records

A total of 125 additional real records were sampled.

NEISS diagnosis codes:

| Code | Category | Sample count |
|---|---|---:|
| 53 | Contusion or abrasion | 32 |
| 57 | Fracture | 31 |
| 59 | Laceration | 31 |
| 64 | Strain or sprain | 31 |
| | Total | 125 |

Records were selected when either the primary or secondary diagnosis matched a selected code. When both matched, the primary diagnosis was used for category assignment.

Capability label: `trauma`.

Sampling seed: `20270102`.

## 5. Severity labelling methodology

NEISS disposition describes the patient's emergency-department outcome. It is not an official clinical severity classification.

For this prototype, the following project-specific proxy was used:

| NEISS disposition | Description | Project severity |
|---|---|---:|
| 1 | Treated and released | 3 |
| 2 | Treated and transferred | 2 |
| 4 | Treated and admitted | 2 |
| 5 | Held for observation | 2 |
| 8 | Fatality | 1 |
| 6 | Left without being seen | Excluded |

These mappings are experimental dataset labels only. They are not clinically validated and must not be interpreted as medical triage guidance.

## 6. Synthetic neonatal records

Fifty fictional newborn-related notes were created because suitable real newborn examples were difficult to obtain for this project.

- Capability: `neonatal`
- Number of examples: 50
- Illustrative severity 1 labels: 15
- Illustrative severity 2 labels: 15
- Illustrative severity 3 labels: 20

These examples are synthetic and must not be represented as actual patient records or medically validated assessments.

Sampling seed: Not applicable.

## Cleaning

We removed the diagnosis (everything after "DX") from each note, because a dispatcher would not have it. We also removed 26 burn records that were frostbite, cold injuries or other problems, or that were unclear without the diagnosis. The sample counts above are from before this step.

## 7. Data limitations and responsible use

1. The dataset is a small prototype training sample, not a nationally representative dataset.
2. The real records originate from NEISS, whose scope is defined by CPSC reporting criteria.
3. Disposition-based severity labels are proxies and may not reflect actual injury severity.
4. Neonatal examples are fictional and require expert review before any clinical interpretation.
5. The dataset must not be used to make real-world emergency dispatch or treatment decisions.
6. Before sharing the CSV publicly, review narratives for identifying information and unsuitable graphic content.
7. Preserve the distinction between real NEISS records and synthetic examples in all reports and evaluations.

## 8. References

1. U.S. Consumer Product Safety Commission. National Electronic Injury Surveillance System (NEISS).
   https://www.cpsc.gov/Research--Statistics/NEISS-Injury-Data

2. CPSC NEISS Query Builder.
   https://www.cpsc.gov/cgibin/NEISSQuery/home.aspx

3. CPSC Instructions for Using the NEISS Estimates Query Builder.
   https://www.cpsc.gov/Research--Statistics/NEISS-Injury-Data/Instructions-for-Using-the-NEISS-Estimates-Query-Builder

---
Prepared for the CityBed university project.