# Eyvora

Eyvora is a Windows eye-gaze dwell-click application implemented in `py_tests/dwell_click.py`. It combines visual and auditory stimuli to create an autonomous, natural, and immersive interactive experience.

The kit includes a projector and a Tobii Eye Tracker 5. This repo contains the UX application and eye-tracking functionality.

## Workflow

1. Connect to a Tobii tracker.
2. Process incoming gaze samples.
3. Detect a stable gaze dwell.
4. Display a click-through visual indicator.
5. Click at the current cursor position.

## Dependencies

- **Windows cursor input** — Cursor positioning
- **PyAutoGUI** — Clicking after a dwell