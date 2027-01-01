# Expected results for rev 1 (`v1.0.0`)

Part of `PROTOCOL.md` and signed with it. Written before any scored record exists (DRAFT by Claude, for Marty to edit and sign).

Each is stated so the scored run can prove it wrong. P is the stated probability; ranges are the development 90 % ranges (`notebooks/models_review.ipynb`).

## Simulated systems (held out and new parameters)
- S1. LQN (full state) all-eigenvalues-within-10 % falls inside its development range: 41-62 % at 0 % noise, 34-57 % at 1 %. *P = 0.7*
- S2. At 1 % noise the order is SINDy, then the reservoir (free run SINDy) and LQN together, then RKNet, then the pretrained models. *P = 0.5*
- S3. DynaMix and Panda score at most 15 % on every readout. *P = 0.85*
- S4. Every method scores lower from one signal (delay embedding) than from the full state. *P = 0.9*
- S5. Scores on the new-parameter systems are within the held-out systems' ranges. *P = 0.7*

## Circuit boards
- B1. (Rewritten 2026-12-30: the ripple was a rig artifact, `data/HARDWARE.md` rule 3.) On clean records, global fits (SINDy, RKNet, reservoir) do as well on jerk as on the simulated jerk-like systems at matched noise. *P = 0.5* (Marty to set)
- B2. The two boards of each design agree within their resampling ranges. *P = 0.7*
- B3. LQN finds x* within 0.2 std on every jerk setting, from the full state. *P = 0.6*

## Wild data

Blind predictions per record, written before the records are opened: `notes/wild-predictions.md`, signed with this file.
