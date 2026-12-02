# src/jarvis/config_coach.py
"""R8's settings (docs/plans/r8-vision.md v8.0.3 D12; I0 seam S22), a base class of
`jarvis.config.Settings` like R18's `config_calls.CallsConfig` and R5.2's
`config_voice.LocalSpeechConfig`: every key is read like any other (`JARVIS_<NAME>`, .env) and
reached as `settings.<name>`; config.py stays near its size guard. Pydantic only.

- `coach_enabled`: the coaches' routes and stores are offered (each coach still starts only when
  he switches it on and taps; nothing is kept without the token key).
- `coach_keep_days`: how long kept coach results are kept (D12: 90 days, settable 7 to 365); the
  daily sweep deletes older days. R9: his meals are kept as long (docs/plans/r9-kitchen.md D11).

R9 I0 (docs/plans/r9-kitchen.md v9.0.1 section 7.1, seam S14): `KitchenVisionConfig`, a base of
`CoachConfig`, so config.py stays at its size guard (its class line and imports unchanged):

- `kitchen_vision_enabled`: the kitchen's routes and stores are offered (each coach still starts
  only from his tap; nothing is kept without the token key or before he confirms).
- `kitchen_ask_enabled`: "Ask Claude about this dish" is offered (D4: built, used only on his tap,
  after its price card; off here, the route answers 404 `ask_off`).

R9.1 I0 (docs/plans/r9-1-kitchen-camera.md v9.1.1 section 7.1, seam S10): `KitchenCameraConfig`, a
base of `KitchenVisionConfig`, for the same reason:

- `kitchen_camera_enabled`: the kitchen camera's routes and store are offered (a camera still
  looks only in a session he starts, after its no-cloud check; off here, the routes answer 404
  `kitchen_camera_off` and no kitchen session reaches the laptop).

R10 I0 (docs/plans/r10-care.md v10.0.1 section 7.1, seam S9): `CareConfig`, a base of
`KitchenCameraConfig`, for the same reason:

- `care_enabled`: Camera -> Care's routes, store and Privacy rows are offered (each check still
  starts only from his tap; nothing is kept without the token key, before Confirm, or for a person
  without their own yes; off here, every route answers 404 `care_off`).
- `care_keep_days`: how long readings are kept until he sets his own in Care -> Settings (D4: 90
  days, 7 to 365; skin keeps its own 30 days there).
"""

from __future__ import annotations

from pydantic import BaseModel, Field

COACH_KEEP_DAYS = 90
COACH_KEEP_RANGE = (7, 365)
CARE_KEEP_DAYS = 90


class CareConfig(BaseModel):
    care_enabled: bool = True
    care_keep_days: int = Field(
        default=CARE_KEEP_DAYS, ge=COACH_KEEP_RANGE[0], le=COACH_KEEP_RANGE[1]
    )


class KitchenCameraConfig(CareConfig):
    kitchen_camera_enabled: bool = True


class KitchenVisionConfig(KitchenCameraConfig):
    kitchen_vision_enabled: bool = True
    kitchen_ask_enabled: bool = True


class CoachConfig(KitchenVisionConfig):
    coach_enabled: bool = True
    coach_keep_days: int = Field(
        default=COACH_KEEP_DAYS, ge=COACH_KEEP_RANGE[0], le=COACH_KEEP_RANGE[1]
    )


__all__ = [
    "CARE_KEEP_DAYS",
    "COACH_KEEP_DAYS",
    "COACH_KEEP_RANGE",
    "CareConfig",
    "CoachConfig",
    "KitchenCameraConfig",
    "KitchenVisionConfig",
]
