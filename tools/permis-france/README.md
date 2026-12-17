# Permis France — content sources

- `bank1.py` … `bank6.py`: the French code questions (French text, options, right answers, explanation) with the Arabic translation.
- `figs.py`: draws every picture (signs, lights, markings, warning lights, situations) into `data/figures.bytes`.
- `build.py`: writes `listato_b.json`, `q_ar.json`, `ex_fr.json`, `ex_ar.json` and the picture pack.
- `theory.py`, `ui_new.py`: theory cards and the interface texts changed for the French edition.

Rebuild: `pip install cairocffi pillow` (and the Noto Color Emoji font), then
`python3 tools/permis-france/build.py Assets/PatenteArabo/Resources/PatenteArabo`
