# Theory Ready UK: British theory test edition (branch uk-theory)
- `bank_a/b/c.txt`: own questions in 14 topics, `bank_v.txt`: questions about 3D videos, `lessons.txt`. Format: picture | question | right | wrong x3 | explanation.
- `figs.py` (shared kit), `figs_uk.py` (British signs and left-hand situations), `icon.py`, `ui_uk.py` (interface en + ar).
- Rebuild: `build.py Assets/PatenteArabo/Resources/PatenteArabo`, `ui_uk.py Assets/PatenteArabo/Resources/PatenteArabo/i18n`.
- `Drive/HazardScene.cs`: 14 kinds of hazard built live in 3D from a seed; `Pages/HazardPages.cs`: practice, 14-clip mock (44/75), video overlay.
- Left-hand traffic: the 3D world is built right-handed and shown mirrored (`MirrorView`); sign faces are flipped in `Mats.Sign`.
- Our own questions and clips only. DVSA questions and clips need a DVSA licence.
