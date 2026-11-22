import ctypes
import time

# 1. Load the Tobii Stream Engine DLL (Use raw string r"..." for Windows paths)
DLL_PATH = r"C:\Program Files\Tobii\Tobii EyeX\tobii_stream_engine.dll"
tobii = ctypes.CDLL(DLL_PATH)

# 2. Define C data structures for the callback
class TobiiGazePoint(ctypes.Structure):
    _fields_ = [
        ("timestamp_us", ctypes.c_int64),
        ("validity", ctypes.c_int),
        ("position_xy", ctypes.c_float * 2),
    ]

URL_CALLBACK = ctypes.CFUNCTYPE(None, ctypes.c_char_p, ctypes.c_void_p)
GAZE_CALLBACK = ctypes.CFUNCTYPE(None, ctypes.POINTER(TobiiGazePoint), ctypes.c_void_p)

# 3. Initialize API and find the Eye Tracker 5 URL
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

# 4. Connect to the device and subscribe to gaze coordinates
device = ctypes.c_void_p()
tobii.tobii_device_create(api, device_url, 1, ctypes.byref(device))

def on_gaze(gaze_ptr, user_data):
    gaze = gaze_ptr.contents
    if gaze.validity == 1:
        x = gaze.position_xy[0]
        y = gaze.position_xy[1]
        print(f"Gaze X: {x:.3f}, Y: {y:.3f}")

# (0.000, 0.000) top-left
# (0.500, 0.500) exact center
# (1.000, 1.000) bottom-right

gaze_cb = GAZE_CALLBACK(on_gaze)
tobii.tobii_gaze_point_subscribe(device, gaze_cb, None)

# 5. Process callbacks for 5 seconds
start = time.time()
while time.time() - start < 5:
    tobii.tobii_wait_for_callbacks(1, ctypes.byref(device))
    tobii.tobii_device_process_callbacks(device)

# 6. Clean up
tobii.tobii_gaze_point_unsubscribe(device)
tobii.tobii_device_destroy(device)
tobii.tobii_api_destroy(api)
print("Done!")
