# import time
# import tobii_research as tr

# # Find the connected eye tracker
# found_eyetrackers = tr.find_all_eyetrackers()
# my_eyetracker = found_eyetrackers[0]
# print("Connected to:", my_eyetracker.model)

# # Print eye coordinates when data arrives
# def gaze_data_callback(gaze_data):
#     left = gaze_data['left_gaze_point_on_display_area']
#     right = gaze_data['right_gaze_point_on_display_area']
#     print(f"Left eye: {left} \t Right eye: {right}")
 
# # Collect data for 5 seconds
# my_eyetracker.subscribe_to(tr.EYETRACKER_GAZE_DATA, gaze_data_callback, as_dictionary=True)
# time.sleep(5)
# my_eyetracker.unsubscribe_from(tr.EYETRACKER_GAZE_DATA, gaze_data_callback)
# print("Done!")
