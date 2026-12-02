# src/jarvis/coach/kitchen/__init__.py
"""R9.1, the kitchen camera's cloud half (docs/plans/r9-1-kitchen-camera.md v9.1.1 sections 4.7,
4.8, 6; skill: Health & Wellbeing, ADR-20's 11th; ADR-71 to ADR-74).

I0 (seam S8) built the frozen parts: the models (`models`: his tiffin lists, prep plans, the
steps' camera events and the running sessions, and `part_of`, the session the laptop sees as
numbers and fixed labels), the sealed store (`store`: `kitchen_camera/{uid}` under the keyring's
`kitchen` purpose), the ports the builders implement (`ports`) and Privacy's two rows (`privacy`).
Builders fill their own modules: G `lists` and `prep_plan`; H `sessions`, `steps` and
`boil_alert` (the boil-over warning pushed to his phone, an extra warning only).

Never a picture, a region or his words on the laptop: lists and step tags are data in the cloud
(his words are data, never instructions); the laptop gets slot, compartment and spot numbers,
fixed object labels and step events (`jarvis.home.ports.KitchenPart`).
"""
