import ctypes
import math
import threading
import time
import tkinter as tk

# --- SETTINGS ---
DWELL_TIME = 2.5      # secs to stare before clicking 
DWELL_RADIUS = 65      # pixels the eyes can drift while staring
SMOOTHING = 0.35       # gaze responsiveness (0.1 = smooth, 0.5 = fast)
COOLDOWN = 2.0         # secs to wait after a click before starting a new dwell

DLL_PATH = r"C:\Program Files\Tobii\Tobii EyeX\tobii_stream_engine.dll"
tobii = ctypes.CDLL(DLL_PATH)

class TobiiGazePoint(ctypes.Structure):
    _fields_ = [
        ("timestamp_us", ctypes.c_int64),
        ("validity", ctypes.c_int),
        ("position_xy", ctypes.c_float * 2),
    ]

URL_CALLBACK = ctypes.CFUNCTYPE(None, ctypes.c_char_p, ctypes.c_void_p)
GAZE_CALLBACK = ctypes.CFUNCTYPE(None, ctypes.POINTER(TobiiGazePoint), ctypes.c_void_p)

api = ctypes.c_void_p()
tobii.tobii_api_create(ctypes.byref(api), None, None)

device_url = None
def on_url(url, user_data):
    global device_url
    if device_url is None:
        device_url = url

url_cb = URL_CALLBACK(on_url)
tobii.tobii_enumerate_local_device_urls(api, url_cb, None)

if not device_url:
    print("No tracker found! Make sure Tobii Experience is running.")
    exit()

device = ctypes.c_void_p()
tobii.tobii_device_create(api, device_url, 1, ctypes.byref(device))

# --- GAZE TRACKING ---
smooth_x, smooth_y = 0.5, 0.5
running = True

def on_gaze(gaze_ptr, user_data):
    global smooth_x, smooth_y
    gaze = gaze_ptr.contents
    if gaze.validity == 1:
        raw_x, raw_y = tuple(gaze.position_xy)
        smooth_x = (SMOOTHING * raw_x) + ((1 - SMOOTHING) * smooth_x)
        smooth_y = (SMOOTHING * raw_y) + ((1 - SMOOTHING) * smooth_y)

gaze_cb = GAZE_CALLBACK(on_gaze)
tobii.tobii_gaze_point_subscribe(device, gaze_cb, None)

def tobii_loop():
    while running:
        tobii.tobii_device_process_callbacks(device)
        time.sleep(0.01)

threading.Thread(target=tobii_loop, daemon=True).start()

def perform_left_click(x, y):
    ctypes.windll.user32.SetCursorPos(int(x), int(y))
    ctypes.windll.user32.mouse_event(0x0002, 0, 0, 0, 0)  # left-down
    time.sleep(0.05)
    ctypes.windll.user32.mouse_event(0x0004, 0, 0, 0, 0)  # left-up

# --- TRANSPARENT DWELL OVERLAY ---
root = tk.Tk()
root.overrideredirect(True)
root.attributes("-topmost", True)
root.attributes("-transparentcolor", "black")
root.attributes("-alpha", 0.85)

screen_w = root.winfo_screenwidth()
screen_h = root.winfo_screenheight()
root.geometry(f"{screen_w}x{screen_h}+0+0")

# click-through window styles
hwnd = ctypes.windll.user32.GetParent(root.winfo_id())
styles = ctypes.windll.user32.GetWindowLongW(hwnd, -20)
ctypes.windll.user32.SetWindowLongW(hwnd, -20, styles | 0x80000 | 0x20)

canvas = tk.Canvas(root, width=screen_w, height=screen_h, bg="black", highlightthickness=0)
canvas.pack()

RADIUS = 38

outer_circle = canvas.create_oval(0, 0, RADIUS*2, RADIUS*2, outline="#00E5FF", width=2)
inner_dot = canvas.create_oval(0, 0, 12, 12, fill="#00E5FF", outline="")
progress_arc = canvas.create_arc(
    0, 0, RADIUS*2, RADIUS*2,
    start=90, extent=0, style=tk.ARC, outline="#00FF88", width=6
)

anchor_x, anchor_y = None, None
dwell_start = None
last_click_time = 0

def update_overlay():
    global anchor_x, anchor_y, dwell_start, last_click_time

    px = int(smooth_x * screen_w)
    py = int(smooth_y * screen_h)
    now = time.time()

    canvas.coords(outer_circle, px - RADIUS, py - RADIUS, px + RADIUS, py + RADIUS)
    canvas.coords(inner_dot, px - 6, py - 6, px + 6, py + 6)
    canvas.coords(progress_arc, px - RADIUS, py - RADIUS, px + RADIUS, py + RADIUS)

    if now - last_click_time < COOLDOWN:
        canvas.itemconfig(progress_arc, extent=0)
        anchor_x = None
        root.after(16, update_overlay)
        return

    # check if user staring near ANCHOR POINT
    if anchor_x is None:
        anchor_x, anchor_y = px, py
        dwell_start = now
    else:
        distance = math.hypot(px - anchor_x, py - anchor_y)
        if distance <= DWELL_RADIUS:
            elapsed = now - dwell_start
            progress = min(elapsed / DWELL_TIME, 1.0)
            
            # draw clockwise progress ring (0 to -359.9 degrees)
            angle = -359.9 * progress
            canvas.itemconfig(progress_arc, extent=angle)

            # trigger click when ring completes
            if progress >= 1.0:
                print(f"Dwell click triggered at ({px}, {py})!")
                perform_left_click(px, py)
                last_click_time = now
                anchor_x = None
                canvas.itemconfig(progress_arc, extent=0)
        else:
            # eyes moved away—reset the anchor and progress ring
            anchor_x, anchor_y = px, py
            dwell_start = now
            canvas.itemconfig(progress_arc, extent=0)

    root.after(16, update_overlay)

print(f"Dwell-click active ({DWELL_TIME}s hold)! Press Ctrl+C in terminal to stop.")
update_overlay()

try:
    root.mainloop()
except KeyboardInterrupt:
    pass
finally:
    running = False
    tobii.tobii_gaze_point_unsubscribe(device)
    tobii.tobii_device_destroy(device)
    tobii.tobii_api_destroy(api)
    print("Closed.")