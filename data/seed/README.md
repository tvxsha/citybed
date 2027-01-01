# CityBed seed data

Demo data for the CityBed university prototype. Not for real emergencies.

## `hospitals.json`
12 demo hospitals (`H01` to `H12`).
- **Real:** the locations, from OpenStreetMap.
- **Made up:** names, capabilities, beds, ventilators, trust scores and update times. They don't describe any real hospital.

## `ambulances.json`
10 made-up ambulances (`A01` to `A10`) around Vellore.

The fields follow `docs/contract.md`.

## Source
- Hospital locations from [OpenStreetMap](https://www.openstreetmap.org/), using [Overpass Turbo](https://overpass-turbo.eu/)
- Filter: `amenity=hospital`
- Area: `12.85, 79.05, 13.02, 79.25`
- Downloaded: 2027-01-01

© OpenStreetMap contributors, available under the Open Database License (ODbL). See https://www.openstreetmap.org/copyright