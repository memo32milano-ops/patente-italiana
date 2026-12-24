# Führerschein Deutschland: German class B edition

- `bank1.py` to `bank4.py`: 180 original questions (picture, points, German, answers, explanation, Arabic, number to type).
- `figs.py` (shared kit), `figs_de.py` (German signs and situations). `lessons.py`: 26 lessons in German, Arabic and English. `ui_new.py`: interface texts.
- Rebuild: `pip install cairocffi pillow`, then `python3 tools/fuehrerschein/build.py Assets/PatenteArabo/Resources/PatenteArabo` and `python3 tools/fuehrerschein/ui_new.py Assets/PatenteArabo/Resources/PatenteArabo/i18n`.
- Exam rules: FeV Anlage 7 as in force in December 2026 (30 questions, 110 points, 10 error points, not two wrong 5-point questions).
- To do before 1 July 2027: new scoring of the reform (one point each, at most 3 errors, marked key questions), once the regulation is published.
- Products: pay once 14.99 EUR and monthly 6.99 EUR. App Store ids have the prefix `fs_`.
- The store steps run only when `play_go.txt`, `ios_go.txt` or `asc_go.txt` change. Submission to review needs the owner's go.
