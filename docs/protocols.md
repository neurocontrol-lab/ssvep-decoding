# Recording protocols

| Intent | When to use it |
|---|---|
| **Diagnostic** | Check electrode contact, acquisition, display timing, or maze integration. |
| **Development** | Compare window lengths, harmonic counts, or decision thresholds. Replays of development recordings belong here. |
| **Evaluation** | Record fresh data after fixing the protocol, decoder settings, and scoring rules. Use separate data for tuning. |

Use **Single target** to check responses at a known stimulus frequency. Use **Four targets** to test gaze selection while the other targets also flicker. Use **Rest only** to measure how often the decoder emits a command without flicker.

Before a run, record the montage, display profile, viewing distance, and any setup changes that could affect the comparison. Use the run label for its intent, for example `contact-check` or `baseline`. Keep the source recording paired with its original stimulus log.

The launcher starts EEG before the first cue and records a five-second tail after the stimulus ends. Summaries label windows using recorded host timing and exclude cue transitions. Replay uses original decoder timestamps matched by sample sequence, with interpolation between nearby original updates when needed. This alignment is approximate. Overlapping windows do not count as independent trials, and host flip timestamps do not establish optical onset.

The [session catalog](results/session-catalog.md) describes the recorded sessions and where to find their outputs.

## Check a saved target profile

Compare the programmed flicker with the decoder reference before interpreting a run. In a separate Python 3.10+ environment, from the repository root, run

```sh
python -m pip install sstim==0.5.1
python examples/target_timing.py ssvep_decoding/profiles/stimulus_60hz.json timing.ttl --base https://example.org/plan/a/
python -m unittest discover -s examples -p test_target_timing.py
```

[The example](../examples/target_timing.py) reads only the profile JSON and downloads public validation rules on first use. You can substitute a launcher’s saved `stimulus_profile.json`. Use a new output file and a distinct base URL you control for each plan you share.

For `forward`, three bright frames out of seven give a duty cycle of 3/7. At 60 Hz the nominal rate is 60/7 ≈ 8.571 Hz. Set `reference_hz` to 8.55 in a copy and only the decoder column changes. The [SSTIM](https://w3id.org/sstim) Turtle file lets another lab read the nominal rate and duty cycle by target ID, with the decoder reference in the description.

This describes the four configured targets during active cues. Keep the trial log for single-target selection, rest and actual flip timing, and use optical measurements for emitted light.
