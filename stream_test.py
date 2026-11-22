import ctypes
import time

# load Tobii Stream Engine DLL
DLL_PATH = r"C:\Program Files\Tobii\Tobii EyeX\tobii_stream_engine.dll"
tobii = ctypes.CDLL(DLL_PATH)

# define C data structures for callback
class TobiiGazePoint(ctypes.Structure):
    _fields_ = [
        ("timestamp_us", ctypes.c_int64),
        ("validity", ctypes.c_int),
        ("position_xy", ctypes.c_float * 2),
    ]

URL_CALLBACK = ctypes.CFUNCTYPE(None, ctypes.c_char_p, ctypes.c_void_p)
GAZE_CALLBACK = ctypes.CFUNCTYPE(None, ctypes.POINTER(TobiiGazePoint), ctypes.c_void_p)

# initialize API and find Eye Tracker loc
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

print("Connecting to:", device_url.decode())

# connect device and subscribe to gaze coordinates
device = ctypes.c_void_p()
tobii.tobii_device_create(api, device_url, 1, ctypes.byref(device))
# (0.000, 0.000) top-left
# (0.500, 0.500) exact center
# (1.000, 1.000) bottom-right

# Store incoming points in lists
x_samples = []
y_samples = []

def on_gaze(gaze_ptr, user_data):
    gaze = gaze_ptr.contents
    if gaze.validity == 1:
        x_samples.append(gaze.position_xy[0])
        y_samples.append(gaze.position_xy[1])

gaze_cb = GAZE_CALLBACK(on_gaze)
tobii.tobii_gaze_point_subscribe(device, gaze_cb, None)

def get_closest_corner(x, y, deadzone=0.15):
    # check gaze within the center deadzone (e.g., between 0.35 and 0.65)
    if abs(x - 0.5) < deadzone and abs(y - 0.5) < deadzone:
        return "Center"
    
    vertical = "Top" if y < 0.5 else "Bottom"
    horizontal = "Left" if x < 0.5 else "Right"
    return f"{vertical}-{horizontal}"

INTERVAL = 0.5
TOTAL_TIME = 5.0

start_time = time.time()
last_print_time = start_time

# callbacks 5 seconds
# start = time.time()
# while time.time() - start < 5:
#     tobii.tobii_wait_for_callbacks(1, ctypes.byref(device))
#     tobii.tobii_device_process_callbacks(device)

while time.time() - start_time < TOTAL_TIME:
    tobii.tobii_wait_for_callbacks(1, ctypes.byref(device))
    tobii.tobii_device_process_callbacks(device)

    now = time.time()
    if now - last_print_time >= INTERVAL:
        if x_samples:
            avg_x = sum(x_samples) / len(x_samples)
            avg_y = sum(y_samples) / len(y_samples)
            corner = get_closest_corner(avg_x, avg_y)
            
            print(f"[{corner}] Average Gaze ({len(x_samples)} pts) -> X: {avg_x:.3f}, Y: {avg_y:.3f}")

            if corner == "Top-Left":
                print("  -> Action: Looking at Top-Left!")
            elif corner == "Bottom-Right":
                print("  -> Action: Looking at Bottom-Right!")
            
            x_samples.clear()
            y_samples.clear()
        last_print_time = now

gaze_cb = GAZE_CALLBACK(on_gaze)
tobii.tobii_gaze_point_subscribe(device, gaze_cb, None)

#clean up
tobii.tobii_gaze_point_unsubscribe(device)
tobii.tobii_device_destroy(device)
tobii.tobii_api_destroy(api)
print("Done!")
