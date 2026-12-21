# Jiu-Jitsu Round Timer

A local Tkinter interval timer for individual rounds and multi-block workouts.
Use Python 3.10+ with Tk installed. No third-party packages are needed.

## Launch

From this project folder, run:

```bash
python main.py
```

On systems where Python 3 is installed as `python3`, run `python3 main.py`.
Use `python -m tkinter` to check that Tk is available.

## Controls

- Enter whole seconds and a round count. With an empty list, Start and Save
  use the fields directly. Start applies the settings. Reset restores the last
  session to Ready. Start again to apply new settings.
- For a workout, enter each block and click Add. Select a row to populate the
  fields, then use Apply edit, Up, Down or Remove. While the list has rows,
  Start and Save use those rows. Remove all rows to return to a single timer.
- Save creates a unique name. Choose a name in the dropdown and click Load,
  Rename or Delete. A single block loads directly into the fields. Presets
  include get-ready and warning settings. Mute applies to the current app.
- Under Sound & display, enable Get ready for a countdown before round one (default 10 seconds).
  Set the warning in seconds. A round exactly as long as the warning triggers
  it immediately. Shorter rounds skip it. Windows uses two high warning tones,
  a single boundary tone and a rising three-note finish. Other platforms use
  two, one and three Tk bells respectively. Preview buttons use the same cues.
- Reduce motion disables the phase colour transition and warning pulse.
  The accent animation has its own short chain of Tk callbacks. It never
  advances the timer. The toggle resets when the app closes.
- Pause and Resume also work with Space during a session. F11 toggles full
  screen. Esc restores the controls. Exit with the window close button.

## Design

`main.py` schedules one recurring Tk callback every 50 ms. Start never
schedules another callback. A queue keeps Windows audio off the UI thread.
`timer.py` compares a monotonic clock with the phase deadline and rounds the
display up to whole seconds. A late callback advances from the old deadline,
so UI delays do not accumulate. Pause stores the fractional time left.
Resume builds a new deadline from that value.

Ready leads into Round. Each completed round adds its duration to training.
Rest runs only between repeats of the same block and contributes to the rest
total on completion. Zero rest and block changes go directly to the next
round with one bell. The last round goes straight to Finished. Get-ready
and paused intervals never contribute to totals.

`presets.py` stores both session types as lists of blocks in `presets.json`
beside the script. A missing file starts an empty library. Writes replace
the file after serializing a temporary copy. If the file is invalid, back
it up and repair it or move it aside. The app reports the error and leaves
the file untouched. Timing still works.

## Tests

Run `python -B -m unittest -v` from this folder. Tests inject a fake clock
and use temporary files. No window or waiting is required.

All eight automated tests passed before publication. Desktop layout and audio playback were outside that run.

Run `python -B check_ui.py` for a roughly 55-second desktop check. Leave
the window focused and avoid interacting while it runs. It exercises Space,
Esc, block edits, preset round trips and the following sessions with audio.

| Settings | Expected sequence | Training / rest |
| --- | --- | --- |
| 2 × 10 s, 3 s rest | Round 1 → Rest → Round 2 → Finished | 00:20 / 00:03 |
| 5 s warm-up, then 2 × 10 s sparring, 3 s rest | Warm-up → Sparring 1 → Rest → Sparring 2 → Finished | 00:25 / 00:03 |

The check also measures the layout at 960×760, 760×610 and full screen,
  tests mute and Tab navigation, and runs two one-second rounds without rest.
  Listen for one warning per eligible round and a distinct finish cue.
Manually check mute, preview volume, full-screen readability and invalid input
messages on your display.


