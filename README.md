# CityBed

**Live hospital capacity and ambulance dispatch**

CityBed helps ambulance dispatchers choose the hospital that can treat a patient soonest, not just the nearest one.

> University prototype using made-up hospitals and patients. Not for real emergencies.

**Status:** in development. See the [roadmap](ROADMAP.md) for progress.

## The problem
The nearest hospital may not have a free ICU bed, a ventilator or the right specialist. The patient then has to be moved again, which wastes important time. Hospital bed data can also be old or wrong.

## How it works
1. Hospitals update their beds, equipment and specialists.
2. The dispatcher logs an emergency.
3. CityBed removes hospitals that can't treat the case and ranks the rest by expected time to treatment.
4. The dispatcher sees the top 3 with reasons, then confirms or overrides.
5. The bed is held for a limited time and the ER gets an alert.
6. If the ER rejects the patient, CityBed suggests the next best hospital.

## Planned features

**Core**
- Live hospital capacity with stale data warnings
- Trust score for each hospital's data
- Hospital ranking with plain-language reasons
- Bed holds, ER alerts and rerouting
- Ambulance map screen
- Hospital-to-hospital transfers
- Health department dashboard

**Smart features**
- Bed availability forecast
- Notes reader that suggests emergency type and severity
- Hindi, Tamil and English speech input
- Ambulance pre-positioning
- Reinforcement learning dispatch experiment

**Testing the idea**

A simulator runs the same emergencies through three methods and compares them:
- CityBed
- Nearest hospital
- Nearest capable hospital showing a free bed

## Tech stack
| Part | Tools |
|---|---|
| Backend | FastAPI, SQLite |
| Frontend | React (Vite), Leaflet |
| Machine learning | scikit-learn, Whisper |
| Simulation and RL | SimPy, Gymnasium, Stable-Baselines3 |
| Testing | pytest |

## Setup (Windows)
You need Git and Python. You'll also need Node.js for the frontend.

```powershell
git clone https://github.com/YOUR-USERNAME/citybed.git
cd citybed
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m pytest
```

Speech and RL need extra packages:

```powershell
pip install -r requirements-extra.txt
```
## Run the backend
```powershell
uvicorn backend.app.main:app --reload
```
Open http://127.0.0.1:8000/docs to see and try the API.

If `models.py` changes, stop the server, delete `citybed.db` and start again.

## Run the frontend
Keep the backend running and open a second terminal:
```bash
cd frontend
npm install
npm run dev
```
Open http://localhost:5173.

## Planned folder structure
```text
backend/    API, database and dispatch logic
frontend/   Screens for each role
ml/         Bed forecast, notes reader, speech, pre-positioning
sim/        Simulator and RL experiment
data/seed/  Made-up hospitals and ambulances
docs/       Contract, experiments, results and report
tests/      Automated tests
```

## Project docs
- [Roadmap](ROADMAP.md): who does what
- [Contract](docs/contract.md): shared names, data formats and API

## Limitations
- All data is made up, so results show how CityBed performs in our simulator, not in real hospitals.
- CityBed only gives suggestions. The dispatcher always makes the final decision.

## Team
| Member | Area |
|---|---|
| Tvisha | App setup, dispatcher, ambulance, bed forecast, notes and speech |
| Vedant | Dispatch logic, simulator, pre-positioning and RL |
| Yaswitha | City data, trust score, hospital, ER, transfers and dashboard |

Made for BACSE204 Software Engineering, VIT Vellore.