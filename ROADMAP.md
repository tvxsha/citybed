# Roadmap

**CityBed: live hospital capacity and ambulance dispatch** · BACSE204 Software Engineering
Team: Tvisha, Vedant, Yaswitha

**Stack:** FastAPI + SQLite (daily work) / Supabase PostgreSQL (demo) · React (Vite) + Leaflet maps · scikit-learn · SimPy

## Rules
- When a task is done, put an x in its box: `- [ ]` → `- [x]`. Tick only your own section.
- One branch per task, named after its ID: `tv-3`, `ve-2`, `ya-4`, … Open a PR into `main`; one teammate reviews it.
- **Now** tasks can start today on dummy data. Other tasks wait for the item in *(needs …)*.
- Names, formats and function inputs come from [docs/contract.md](docs/contract.md). Don't invent your own.
- Before pushing: `python -m pytest` passes.
- Use real public datasets where they exist, and made-up data only for the gaps. Credit every source in a README next to the data.
- Patient data must come from a public dataset with names already removed. Never add data about anyone we know, or from a hospital directly.
- Never show a real hospital's name with our made-up bed counts.

## Avoiding merge conflicts
- Every file has one owner. Edit only the files listed on your own tasks.
- Need a change in someone else's file? Ask them in the group chat.
- Run `git pull` on `main` before starting each new branch.
- Keep branches short: one task, one PR, then merge.
- TV-1 and TV-2 create an empty file for every router and page. Don't create yours before they are merged. After that, the owner takes over.
- Only Tvisha edits shared setup files: `main.py`, `db.py`, `models.py`, `App.jsx`, `index.css`, `api.js` and `docs/contract.md`.
- Exception: Vedant edits `db.py` for VE-12.
- Need a new package? Add it yourself: `npm install <name>` inside `frontend/`, or a new line in `requirements.txt`. Commit it with your task and post the name in the group chat. After pulling, everyone runs `npm install` and `pip install -r requirements.txt` again.
- Never commit `.env` or share the database password on GitHub. `.env.example` has only a fake example.

## Milestones
| Milestone | Finished when |
|---|---|
| 1. Parts | All **Now** tasks are merged |
| 2. Core gate (about mid-semester) | One emergency goes from call to ER acceptance, and a rejection reroutes it |
| 3. Smart features | All **Later** tasks are merged |
| 4. Submission | Experiments, tests, report and slides are done |

**Don't start TV-11, VE-8, VE-9 or VE-10 until Milestone 2 is reached.**

## Workload
| Member | Area | Build | Experiments | Shared | Total |
|---|---|---|---|---|---|
| Tvisha | App setup, dispatcher, ambulance, bed forecast, notes, speech | 62h | 9h | 14h | **85h** |
| Vedant | Dispatch, bed holds, simulator, pre-positioning, RL, Supabase | 65h | 9h | 14h | **88h** |
| Yaswitha | City data, trust score, hospital, ER, transfers, dashboard | 62h | 9h | 14h | **85h** |

## Everyone (14h each)
Tick these in the group chat, not here, so we don't all edit the same lines. Tvisha ticks them once all 3 are done.

- [ ] **ALL-1** · Clone the repo, set up `.venv`, run the tests · 1h
- [ ] **ALL-2** · Read the contract together and agree on it · 1h
- [ ] **ALL-3** · Core gate: run the full flow together and fix what breaks · 3h
- [ ] **ALL-4** · Experiment 10: functional and non-functional test cases for your own area · `docs/experiments/10_testing_<name>.md` · 3h
- [ ] **ALL-5** · Write your report section · `docs/report/<name>.md` · 4h
- [ ] **ALL-6** · Slides, demo practice and viva practice · 2h

## Tvisha · App, dispatcher and ML

### Now
- [x] **TV-1** · FastAPI app, database tables from the contract, and an empty router for every area · `backend/app/main.py`, `db.py`, `models.py`, `routers/` · 6h
- [x] **TV-2** · React app with a route and an empty page for every screen · `frontend/` · 4h
- [x] **TV-3** · Notes reader: suggests emergency type and severity, compared with a keyword baseline. Start with about 30 sample notes · `ml/notes/model.py`, `ml/notes/data/sample.csv`, `tests/test_notes.py` · 6h
- [x] **TV-4** · Generate dummy bed history by hour and weekday · `ml/forecast/dummy_data.py` · 3h
- [x] **TV-5** · Bed forecast for 15–60 minutes ahead, compared with "the last reported number stays the same" · `ml/forecast/train.py`, `ml/forecast/predict.py`, `tests/test_forecast.py` · 7h

### Next
- [ ] **TV-6** · Dispatcher screen: log a case, see the top 3, confirm, or override with a reason. Use dummy recommendations until VE-6 is ready · `frontend/src/pages/Dispatcher.jsx` · *(needs TV-2)* · 8h
- [ ] **TV-7** · Ambulance API, and a screen with a map, destination and status buttons · `backend/app/routers/ambulances.py`, `frontend/src/pages/Ambulance.jsx`, `tests/test_ambulances.py` · *(needs TV-1, TV-2)* · 8h
- [ ] **TV-8** · Login with the 4 roles · `backend/app/routers/auth.py`, `frontend/src/pages/Login.jsx`, `tests/test_auth.py` · *(needs TV-1, TV-2)* · 4h

### Later
- [ ] **TV-9** · Retrain the bed forecast on simulator data; report results against the baseline · `ml/forecast/train.py`, `docs/results/forecast.md` · *(needs TV-5, VE-5)* · 5h
- [ ] **TV-10** · Retrain the notes reader on the full notes file and connect it to the dispatcher form; the dispatcher always confirms · `ml/notes/model.py`, `backend/app/routers/notes.py`, `frontend/src/pages/Dispatcher.jsx` · *(needs TV-3, TV-6, YA-2)* · 3h
- [ ] **TV-11** · English speech input using Whisper · `ml/speech/transcribe.py`, `backend/app/routers/notes.py`, `frontend/src/pages/Dispatcher.jsx` · *(needs TV-10, core gate)* · 8h

### Experiments
- [ ] **EXP-3** · ER diagram · `docs/experiments/03_er_diagram.md` · 3h
- [ ] **EXP-7** · Use case and class diagrams · `docs/experiments/07_use_case_class.md` · 3h
- [ ] **EXP-9** · Package, component and deployment diagrams · `docs/experiments/09_package_component_deployment.md` · 3h

## Vedant · Dispatch, simulator and RL

### Now
- [x] **VE-1** · Hospital ranking with a capability filter, score and plain-language reasons. Use dummy ETA, trust and bed chances · `backend/app/services/ranking.py`, `tests/test_ranking.py` · 7h
- [x] **VE-2** · Bed holds that expire; test that two ambulances can't take the same last bed · `backend/app/services/holds.py`, `tests/test_holds.py` · 5h
- [x] **VE-3** · Simulator: city, hospitals, random emergencies and stale hospital data. Use made-up hospitals until YA-1 is ready · `sim/engine.py`, `tests/test_sim.py` · 8h

### Next
- [x] **VE-4** · Emergency API that only allows the status changes in the contract · `backend/app/routers/emergencies.py`, `backend/app/services/case_state.py`, `tests/test_emergencies.py` · *(needs TV-1)* · 6h
- [x] **VE-5** · Run 3 policies on the same emergencies and save the results: CityBed, nearest hospital, nearest capable hospital showing a free bed · `sim/policies.py`, `sim/run.py` · *(needs VE-1, VE-3)* · 5h
- [ ] **VE-6** · Dispatch API: recommend, confirm, override, hold bed, alert ER, reroute on rejection · `backend/app/routers/dispatch.py`, `backend/app/services/reroute.py`, `tests/test_dispatch.py` · *(needs TV-1, VE-1, VE-2, VE-4, YA-3)* · 7h
- [ ] **VE-12** · Supabase setup: use PostgreSQL when `DATABASE_URL` is set in `.env`, otherwise SQLite. Run the SQLite-only foreign key setting only on SQLite. Test the bed holds on Supabase, and write setup steps for the team · `backend/app/db.py`, `requirements.txt`, `.env.example`, `docs/supabase.md`, `tests/test_db.py` · *(needs TV-1, VE-2)* · 3h

### Later
- [ ] **VE-7** · Use the real trust score and bed forecast in the ranking · `backend/app/services/ranking.py` · *(needs YA-4, TV-9)* · 2h
- [ ] **VE-8** · Ambulance pre-positioning: predict demand per grid square, suggest parking spots, and add the API · `ml/prepositioning/model.py`, `backend/app/routers/prepositioning.py`, `tests/test_prepositioning.py` · *(needs TV-1, VE-5, core gate)* · 6h
- [ ] **VE-9** · RL environment built on the simulator · `sim/rl/env.py`, `tests/test_rl_env.py` · *(needs VE-5, core gate)* · 5h
- [ ] **VE-10** · Train RL and compare it with our ranking. This is an experiment, so "RL did not win, and here is why" is a valid result · `sim/rl/train.py`, `docs/results/rl.md` · *(needs VE-9)* · 8h
- [ ] **VE-11** · Result charts over many simulator runs, with confidence intervals · `sim/plots.py`, `docs/results/simulator.md` · *(needs VE-5)* · 3h

### Experiments
- [ ] **EXP-4** · Context diagram and DFD · `docs/experiments/04_dfd.md` · 3h
- [ ] **EXP-5** · State diagrams for emergency, bed hold and ambulance · `docs/experiments/05_state_diagram.md` · 3h
- [ ] **EXP-8** · Sequence diagrams: dispatch, and ER rejection with reroute · `docs/experiments/08_interaction.md` · 3h

## Yaswitha · City data, hospital and ER

### Now
- [x] **YA-2** · Get about 250 real injury descriptions from [NEISS](https://www.cpsc.gov/Research--Statistics/NEISS-Injury-Data), at least half of them burns, and label their type and severity. Write about 50 newborn notes, since real ones are hard to find. Don't use the TV-3 test files · `ml/notes/data/notes.csv`, `ml/notes/data/notes_source.md` · 5h
- [x] **YA-1** · City data: take 12 real hospital locations around Vellore from [OpenStreetMap](https://overpass-turbo.eu/s/1ZBX) and give them made-up names, beds and capabilities. Add 10 made-up ambulances · `data/seed/hospitals.json`, `data/seed/ambulances.json`, `data/seed/README.md` · 4h
- [x] **YA-2** · Get about 250 real injury descriptions from [NEISS](https://www.cpsc.gov/Research--Statistics/NEISS-Injury-Data), at least half of them burns, and label their type and severity. Write about 50 newborn notes, since real ones are hard to find. Don't use the TV-3 test files · `ml/notes/data/notes.csv`, `ml/notes/data/notes_source.md` · 5h
- [x] **YA-3** · Travel time from distance and average speed · `backend/app/services/eta.py`, `tests/test_eta.py` · 3h
- [ ] **YA-4** · Trust score: a simple formula that drops when data is old or patients get rejected · `backend/app/services/trust.py`, `tests/test_trust.py` · 5h

### Next
- [ ] **YA-5** · Hospital API: list hospitals, update beds, reject impossible values, mark stale data · `backend/app/routers/hospitals.py`, `tests/test_hospitals.py` · *(needs TV-1)* · 7h
- [ ] **YA-6** · Hospital screen: update beds, see data age and trust score · `frontend/src/pages/Hospital.jsx` · *(needs TV-2, YA-5)* · 7h
- [ ] **YA-7** · ER alert API: list alerts, accept, or reject with a reason, then call `on_alert_reply` · `backend/app/routers/alerts.py`, `tests/test_alerts.py` · *(needs TV-1)* · 5h
- [ ] **YA-8** · ER screen: incoming patients, ETA, accept and reject buttons · `frontend/src/pages/ER.jsx` · *(needs TV-2, YA-7)* · 5h
- [ ] **YA-9** · Hospital-to-hospital transfer API and screen, built the same way as YA-5 and YA-6 · `backend/app/routers/transfers.py`, `frontend/src/pages/Transfers.jsx`, `tests/test_transfers.py` · *(needs TV-1, TV-2)* · 7h
- [ ] **YA-10** · Health department dashboard: response times, rejections, shortages · `backend/app/routers/dashboard.py`, `frontend/src/pages/Dashboard.jsx` · *(needs TV-1, TV-2)* · 8h

### Later
- [ ] **YA-11** · Pre-positioning heatmap screen · `frontend/src/pages/Prepositioning.jsx` · *(needs TV-2, VE-8)* · 2h
- [ ] **YA-12** · Test speech input on 50 clips from [Svarah](https://huggingface.co/datasets/ai4bharat/Svarah) (Indian-accent English) and 10 emergency calls recorded by the team; report results for each · `docs/results/speech.md` · *(needs TV-11)* · 4h

### Experiments
- [ ] **EXP-1** · Compare process models and justify our choice · `docs/experiments/01_process_model.md` · 3h
- [ ] **EXP-2** · WBS in 4 ways: process, product, geographical, role · `docs/experiments/02_wbs.md` · 3h
- [ ] **EXP-6** · Storyboard and UI mockups · `docs/experiments/06_storyboard_ui.md` · 3h

## Hand-offs
| Item | Made by | Needed by |
|---|---|---|
| Backend app and database | TV-1 | Every API |
| Frontend app | TV-2 | Every screen |
| Labelled notes | YA-2 | TV-10 |
| Travel time | YA-3 | VE-6 |
| Trust score | YA-4 | VE-7 |
| Simulator results | VE-5 | TV-9, VE-8, VE-9, VE-11 |
| Dispatch API | VE-6 | TV-6 (real recommendations) |
| Bed forecast | TV-9 | VE-7 |
| Pre-positioning API | VE-8 | YA-11 |
| Speech input | TV-11 | YA-12 |
| Supabase setup | VE-12 | ALL-3 (core gate) |

## Report split (ALL-5)
| Member | Sections |
|---|---|
| Tvisha | Architecture, data design, bed forecast, notes reader and speech |
| Vedant | Dispatch method, simulator, pre-positioning and RL results |
| Yaswitha | Introduction, process model, requirements, UI, limitations, conclusion |