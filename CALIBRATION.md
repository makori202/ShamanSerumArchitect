# Calibration (10 minutes, once)

Why: the generator writes real Serum 2 parameters, but three units are still hypotheses (see `HYPOTHESES` in
`shaman_serum/engine.py`). Instead of guessing, we measure them with Serum's own display.

1. Double-click `Run_Calibration.bat`.
2. In Serum 2 open the presets in `User / Shaman_Architect / _calibration` one by one.
3. Write down, for each preset, what Serum shows and send it to me:
   - `CAL cutoff x=0.2 / 0.4 / 0.6 / 0.8`: the Filter **cutoff** in Hz.
   - `CAL table-pos 1 / 64 / 128 / 192 / 256`: which wave Osc A shows (sine, saw, square, ...).
   - `CAL env-amount 25 / 50 / 100`: play a low note and tell me how far the cutoff moves (the number on the mod arrow, or just "a little / a lot").
