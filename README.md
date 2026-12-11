# EYVORA

EYVORA is a Windows eye-gaze dwell-click application and a set of browser-based interface mockups for its setup and immersive session screens. It combines visual and auditory stimuli to create an autonomous, natural, and immersive interactive experience.

The kit includes a projector and a Tobii Eye Tracker 5. This repo contains the UX application and eye-tracking functionality.

## Interface mockups

- `html/index.html` to start the screen flow
- each screen in `html/specifics/` and a matching stylesheet in `css/specifics/`
- shared layout and designs in `css/styles.css`
- lightweight screen nav in `js/app.js`

## Eye tracking

Windows eye-tracking scripts are in `py/`:

- `py/dwell_click.py` - gaze dwell and click overlay
- `py/stream_test.py` - Tobii stream test
- `py/tryout.py` - API connection example

## Dependencies
- Windows cursor input — Cursor positioning
- PyAutoGUI — Clicking after a dwell





environment + sound setting pages; basic layouts; toggle sound on/off; js for user preferences save iin local storage; responsiveness sizes


py .\dwell_click.py