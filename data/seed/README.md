\# CityBed Seed Data



\## Purpose



This directory contains seed data for the CityBed university prototype. The data is intended for development, testing, demonstrations, and simulation only. CityBed is not a real emergency-dispatch service.



\## Files



\### 1. `hospitals.json`



Contains 12 demo hospital records (`H01`–`H12`).



\- Latitude and longitude coordinates are sourced from OpenStreetMap (OSM) hospital-tagged map elements within the selected Vellore-area bounding box.

\- The hospital names (`Demo Hospital 1`–`Demo Hospital 12`) are fictional.

\- Capabilities, bed counts, ventilator counts, trust scores, and update timestamps are simulated values created for this prototype.

\- These simulated values do not represent the actual services, capacity, or operational status of any real healthcare facility.



Selected OpenStreetMap element IDs:



| Demo ID | OSM element ID |

|---|---:|

| H01 | 120272987 |

| H02 | 6914957590 |

| H03 | 7257289024 |

| H04 | 6915394481 |

| H05 | 6932166589 |

| H06 | 6933824568 |

| H07 | 6936359946 |

| H08 | 6936359962 |

| H09 | 6936684357 |

| H10 | 6936709044 |

| H11 | 6936770777 |

| H12 | 7257421609 |



\### 2. `ambulances.json`



Contains 10 simulated ambulance records (`A01`–`A10`).



\- Coordinates are fictional demo locations within the Vellore-area simulation.

\- Ambulance IDs and statuses (`idle` or `busy`) are simulated.

\- These records do not identify or represent actual ambulances or emergency-service operations.



\## Data Format



The JSON structures follow the field names and formats defined in the project's `docs/contract.md`.



Hospital records include:

\- `id`, `name`, `lat`, `lng`

\- `capabilities`

\- `resources`

\- `updated\_at`

\- `trust`



Ambulance records include:

\- `id`, `lat`, `lng`

\- `status`



\## Data Sources and Attribution



Hospital location coordinates were obtained from OpenStreetMap data using Overpass Turbo.



\- Source: https://www.openstreetmap.org/

\- Query tool: https://overpass-turbo.eu/

\- Query filter: `amenity=hospital`

\- Bounding box: `12.85, 79.05, 13.02, 79.25`

\- Data snapshot retrieved: 2027-01-01



© OpenStreetMap contributors. OpenStreetMap data is available under the Open Database License (ODbL). See https://www.openstreetmap.org/copyright for attribution and licence information.



\## Important Note



Only the selected hospital location coordinates are based on OpenStreetMap. All hospital identities and operational details, and all ambulance records, are simulated for the CityBed prototype. No real patient records or personally identifiable patient information are included.