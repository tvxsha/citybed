# CityBed contract

Everyone codes against this file. Change it only after all 3 people agree in the group chat.

## Fixed values
- `capability`: cardiac, stroke, trauma, neonatal, burns, general
- `severity`: 1 (critical), 2 (serious), 3 (stable)
- `resource`: general_bed, icu_bed, ventilator
- `role`: dispatcher, hospital, ambulance, health_dept
- Times are UTC ISO strings. Durations are in minutes. Locations are `lat`, `lng`.

## Data
**Hospital**
```json
{
  "id": "H01",
  "name": "Demo Hospital 1",
  "lat": 12.92,
  "lng": 79.13,
  "capabilities": ["cardiac", "general"],
  "resources": {"general_bed": 20, "icu_bed": 3, "ventilator": 2},
  "updated_at": "2026-12-24T07:30:00Z",
  "trust": 0.9
}
```

**Emergency**
```json
{
  "id": 1,
  "lat": 12.95,
  "lng": 79.14,
  "capability": "cardiac",
  "severity": 1,
  "resource": "icu_bed",
  "notes": "chest pain, sweating",
  "status": "logged",
  "hospital_id": null,
  "ambulance_id": null,
  "created_at": "2026-12-24T07:30:00Z",
  "accepted_at": null,
  "arrived_at": null
}
```

**Recommendation**
```json
{
  "hospital_id": "H01",
  "eta_min": 14.0,
  "wait_min": 5.0,
  "p_bed": 0.72,
  "score": 27.4,
  "reason": "4 min farther, but more likely to have an ICU bed"
}
```

**Other tables**
- Ambulance: id, lat, lng, status (idle / busy)
- Hold: id, emergency_id, hospital_id, resource, expires_at, status (active / used / released / expired)
- Alert: id, emergency_id, hospital_id, eta_min, status (pending / accepted / rejected), reject_reason, created_at, replied_at
- Transfer: id, from_hospital_id, to_hospital_id, capability, resource, status (requested / accepted / rejected / completed)
- Override: id, emergency_id, suggested_hospital_id, chosen_hospital_id, reason

## Emergency status
- Normal path: logged → awaiting_er → accepted → picked_up → arrived → closed
- ER rejects: awaiting_er → logged, then recommend again without that hospital
- Can be cancelled any time before picked_up

## Dispatch score (lower is better)
1. Remove hospitals without the needed capability.
2. `p_effective = p_bed * trust`
3. `score = eta_min + wait_min + (1 - p_effective) * TRANSFER_PENALTY`
4. `TRANSFER_PENALTY` starts at 30 minutes. This is our assumption, so test other values.

## Python functions
```python
eta_minutes(from_lat, from_lng, to_lat, to_lng) -> float
trust_score(minutes_since_update, recent_rejections, recent_alerts) -> float   # 0 to 1
predict_p_bed(resource, reported_free, minutes_since_report, at_time, minutes_ahead) -> float   # 0 to 1
rank_hospitals(emergency, hospitals, top_n=3) -> list[dict]
read_notes(text) -> dict      # capability, severity, confidence
transcribe(audio_path) -> dict   # text, language
on_alert_reply(alert_id) -> None   # Vedant: updates the case, reroutes if rejected
```

## API
| Method | Path | Owner |
|---|---|---|
| POST | /auth/login | Tvisha |
| GET | /ambulances | Tvisha |
| PATCH | /ambulances/{id} | Tvisha |
| POST | /notes/read, /notes/transcribe | Tvisha |
| GET, POST | /emergencies | Vedant |
| PATCH | /emergencies/{id}/status | Vedant |
| GET | /dispatch/{emergency_id}/recommendations | Vedant |
| POST | /dispatch/{emergency_id}/confirm | Vedant |
| GET | /prepositioning | Vedant |
| GET | /hospitals | Yaswitha |
| PATCH | /hospitals/{id}/resources | Yaswitha |
| GET | /alerts | Yaswitha |
| PATCH | /alerts/{id} | Yaswitha |
| GET, POST | /transfers | Yaswitha |
| PATCH | /transfers/{id} | Yaswitha |
| GET | /dashboard | Yaswitha |