# EYVORA

EYVORA is a browser-based interface for an eye-gaze dwell-click immersive experience for people with physical mobility limitations. It includes setup screens and interactive environments such as beach, swimming, diving, and playing with fish.

The interface is plain HTML, CSS, and JavaScript. The optional Windows dwell-click script uses an eye tracker to move the mouse pointer and click after you look at one spot for a short period of time.

## You'll need

- Windows 10/11;
- Python 3 installed (the Windows `py` command works in PowerShell);
- Connected (and already calibrated) Tobii Eye Tracker 5;

The dwell-click script uses Python's built-in libraries; you do not need to install packages with `pip`. It does require the Tobii Stream Engine DLL. The script currently looks for it here:

```text
C:\Program Files\Tobii\Tobii EyeX\tobii_stream_engine.dll
```

!!!!!!!!!! 
If the DLL is installed in a different location, update `DLL_PATH` near the top of `py/dwell_click.py` to its actual path.

## 1. Get the project

git clone https://github.com/quinhaz/tobii.git

## 2. Start the interface

In the project folder:

```powershell
py -m http.server 8000
```

Leave this terminal open! Then in a web browser, open:

```text
http://localhost:8000/html/index.html
```

Use the local web address rather than opening the HTML file directly (the pause menu is loaded by JavaScript and needs the local web server)

## 3. Start the dwell-click script

Make sure the Tobii tracker is connected and its software is running (red lights). Open a **second** PowerShell or VS Code terminal in the project folder and run:

```powershell
py .\py\dwell_click.py
```

Keep this terminal open while using the interface. The pointer follows your gaze; hold your gaze in one place for  **2.5 seconds** to click. The script applies a short cooldown after each click. If u think it's too fast, you can directly alter it on line 242 of the file **dwell_click.py** 

To stop the script, focus your eyes on VS Code' terminal and press **Ctrl+C**, you can also use **Alt+f4** but this will close the whole project.

## Project files

- `html/index.html` starts the interface flow;
- `html/specifics/` contains the individual screens;
- `css/` contains the shared and screen-specific styles;
- `js/app.js` handles nav, session controls, and preferences
- `py/dwell_click.py` runs the Windows gaze-based dwell-click script;
- `py/stream_test.py` is a separate Tobii stream test.