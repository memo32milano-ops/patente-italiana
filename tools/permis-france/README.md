# Permis France — content sources

- `bank1.py` … `bank6.py`: the French code questions (French text, options, right answers, explanation) with the Arabic translation.
- `figs.py`: draws every picture (signs, lights, markings, warning lights, situations) into `data/figures.bytes`.
- `build.py`: writes `listato_b.json`, `q_ar.json`, `ex_fr.json`, `ex_ar.json` and the picture pack.
- `theory.py`, `ui_new.py`: theory cards and the interface texts changed for the French edition.

Rebuild: `pip install cairocffi pillow` (and the Noto Color Emoji font), then
`python3 tools/permis-france/build.py Assets/PatenteArabo/Resources/PatenteArabo`

## App Store (iPhone)

- App record "Permis France: Code 2026" (Apple id 6848796718, bundle com.memo.permisfrance) was made by hand in App Store Connect; App Privacy (diagnostics from Google ML Kit, not linked, no tracking) was published there too.
- `tools/permis-france/ios_go.txt` drives `.github/workflows/ios-permis-france.yml` (export, shots, release, submit); `tools/permis-france/asc_go.txt` drives the API-only workflow (products, `store --no-build`, status).
- Screenshots: `python3 tools/permis-france/shots.py <raw folder from branch permis-france-shots> --rotate=90`.
- China mainland is not in the availability list: App Review refuses the app there without a security assessment and an AIGC filing.
- The first version went to App Review together with its purchases through the App Store Connect page (the API refuses the first non-consumable and the first subscription group outside a version submission).
