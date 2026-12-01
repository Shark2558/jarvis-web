# src/jarvis/meals/__init__.py
"""R9, the kitchen's memory of his meals (docs/plans/r9-kitchen.md v9.0.1 sections 4.4, 4.5, 6;
skill: Health & Wellbeing, ADR-20's 11th; ADR-67).

I0 (seams S5, S8, S9, S10, S12) built the frozen parts: the models (`models`: meals, dishes and
their fingerprints, scanned products, his containers), the sealed stores (`store`: meals under the
keyring's `coach` purpose, the dish library, products and containers under `kitchen`), the
Privacy rows (`privacy`), the brain's read-only tool `meals` (`tools`), the ports the builders
implement (`ports`) and the fixed words with the kitchen's not-medical scan (`words`). The
builders fill their own modules: A `service` (logging a confirmed meal), `dishes` (the library's
server half), `plate`, `ask` (the paid dish check) and `data/`; B `products`; D `groups`.

Never a picture: a meal is dish names (his own words, data never instructions), portions, rough
nutrition ("about"), the plate's shares and a recipe id; a fingerprint is 1,280 numbers made from
a photo on the phone, never the photo.
"""
