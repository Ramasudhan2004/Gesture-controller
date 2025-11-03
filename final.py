import cv2
import numpy as np
import mediapipe as mp
import pyautogui
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
import screen_brightness_control as sbc
import pyttsx3
import pygetwindow as gw
import speech_recognition as sr
import time

# Initialize MediaPipe Hands
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.85, min_tracking_confidence=0.85)
mp_draw = mp.solutions.drawing_utils

# Text-to-speech setup
engine = pyttsx3.init()

# Audio control setup
devices = AudioUtilities.GetSpeakers()
interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
volume = cast(interface, POINTER(IAudioEndpointVolume))
volume_range = volume.GetVolumeRange()
min_vol, max_vol = volume_range[0], volume_range[1]
MAX_DISTANCE = 250  # Maximum thumb-index distance for calibration

# Screen dimensions for cursor control
screen_width, screen_height = pyautogui.size()

# Initialize mode
current_mode = "Volume/Brightness Mode"
mode_last_changed = time.time()

# Fingertip colors
finger_colors = {
    'thumb': (0, 0, 255),  # Red
    'index': (255, 0, 0),  # Blue
    'middle': (0, 255, 0),  # Green
    'ring': (0, 255, 255),  # Yellow
    'pinky': (255, 165, 0),  # Orange
}

# Voice command recognition setup
recognizer = sr.Recognizer()
mic = sr.Microphone()

# Helper function to calculate Euclidean distance
def calculate_distance(point1, point2):
    return np.sqrt((point1[0] - point2[0])**2 + (point1[1] - point2[1])**2)

# Function to check if all fingers are open
def are_all_fingers_open(landmarks):
    return (landmarks[mp_hands.HandLandmark.THUMB_TIP].x > landmarks[mp_hands.HandLandmark.THUMB_IP].x and
            landmarks[mp_hands.HandLandmark.INDEX_FINGER_TIP].y < landmarks[mp_hands.HandLandmark.INDEX_FINGER_PIP].y and
            landmarks[mp_hands.HandLandmark.MIDDLE_FINGER_TIP].y < landmarks[mp_hands.HandLandmark.MIDDLE_FINGER_PIP].y and
            landmarks[mp_hands.HandLandmark.RING_FINGER_TIP].y < landmarks[mp_hands.HandLandmark.RING_FINGER_PIP].y and
            landmarks[mp_hands.HandLandmark.PINKY_TIP].y < landmarks[mp_hands.HandLandmark.PINKY_PIP].y)

# Function to process voice commands
def process_voice_command():
    global current_mode
    with mic as source:
        recognizer.adjust_for_ambient_noise(source)
        print("Listening for a command...")
        try:
            audio = recognizer.listen(source, timeout=5)
            command = recognizer.recognize_google(audio).lower()
            print(f"Command received: {command}")

            if "volume mode" in command:
                current_mode = "Volume/Brightness Mode"
                engine.say("Switched to Volume and Brightness Mode")
                engine.runAndWait()
            elif "mouse mode" in command:
                current_mode = "Mouse Mode"
                engine.say("Switched to Mouse Mode")
                engine.runAndWait()
            elif "max mode" in command:
                current_mode = "Maximize Mode"
                engine.say("Switched to Maximize Mode")
                engine.runAndWait()
            else:
                engine.say("Command not recognized")
                engine.runAndWait()
        except sr.WaitTimeoutError:
            print("No command detected, timeout.")
        except sr.UnknownValueError:
            print("Could not understand the command.")
        except sr.RequestError as e:
            print(f"Could not request results from Google Speech Recognition; {e}")

# Window control functions
def maximize_window():
    current_window = gw.getActiveWindow()
    if current_window:
        current_window.maximize()

def minimize_window():
    current_window = gw.getActiveWindow()
    if current_window:
        current_window.minimize()

# Webcam setup
cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)  # Mirror effect
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb_frame)

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            h, w, c = frame.shape
            landmarks = hand_landmarks.landmark

            # Draw colored circles for each fingertip
            for finger, tip_index in {
                'thumb': mp_hands.HandLandmark.THUMB_TIP,
                'index': mp_hands.HandLandmark.INDEX_FINGER_TIP,
                'middle': mp_hands.HandLandmark.MIDDLE_FINGER_TIP,
                'ring': mp_hands.HandLandmark.RING_FINGER_TIP,
                'pinky': mp_hands.HandLandmark.PINKY_TIP,
            }.items():
                tip = landmarks[tip_index]
                cv2.circle(frame, (int(tip.x * w), int(tip.y * h)), 10, finger_colors[finger], cv2.FILLED)

            # Mode actions
            if current_mode == "Volume/Brightness Mode":
                thumb_tip = landmarks[mp_hands.HandLandmark.THUMB_TIP]
                index_tip = landmarks[mp_hands.HandLandmark.INDEX_FINGER_TIP]

                ix, iy = int(index_tip.x * w), int(index_tip.y * h)
                tx, ty = int(thumb_tip.x * w), int(thumb_tip.y * h)

                # Calculate distance and map to volume/brightness
                distance = calculate_distance((ix, iy), (tx, ty))
                distance = min(distance, MAX_DISTANCE)

                delta_x = abs(ix - tx)
                delta_y = abs(iy - ty)

                if delta_y > delta_x:  # Vertical movement: Volume control
                    vol = np.interp(distance, [20, MAX_DISTANCE], [min_vol, max_vol])
                    volume.SetMasterVolumeLevel(vol, None)
                    vol_percent = np.interp(distance, [20, MAX_DISTANCE], [0, 100])
                    cv2.putText(frame, f"Volume: {int(vol_percent)}%", (10, 100), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

                elif delta_x > delta_y:  # Horizontal movement: Brightness control
                    brightness = np.interp(distance, [20, MAX_DISTANCE], [0, 100])
                    sbc.set_brightness(int(brightness))
                    cv2.putText(frame, f"Brightness: {int(brightness)}%", (10, 150), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

            elif current_mode == "Mouse Mode":
                thumb_tip = landmarks[mp_hands.HandLandmark.THUMB_TIP]
                index_tip = landmarks[mp_hands.HandLandmark.INDEX_FINGER_TIP]
                middle_tip = landmarks[mp_hands.HandLandmark.MIDDLE_FINGER_TIP]

                # Move cursor to middle finger position
                mx, my = int(middle_tip.x * w), int(middle_tip.y * h)
                screen_x = np.interp(mx, [0, w], [0, screen_width])
                screen_y = np.interp(my, [0, screen_height], [0, screen_height])
                pyautogui.moveTo(screen_x, screen_y)

                # Left-click when thumb and index are close
                thumb_index_distance = calculate_distance(
                    (thumb_tip.x, thumb_tip.y), (index_tip.x, index_tip.y)
                )
                if thumb_index_distance < 0.02:
                    pyautogui.click()

            elif current_mode == "Maximize Mode":
                thumb_tip = landmarks[mp_hands.HandLandmark.THUMB_TIP]
                pinky_tip = landmarks[mp_hands.HandLandmark.PINKY_TIP]
                index_tip = landmarks[mp_hands.HandLandmark.INDEX_FINGER_TIP]

                # Maximize window if thumb and index are close
                thumb_index_distance = calculate_distance(
                    (thumb_tip.x, thumb_tip.y), (index_tip.x, index_tip.y)
                )
                if are_all_fingers_open(landmarks):
                    maximize_window()
                    cv2.putText(frame, "Window Maximized", (10, 200), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)

                # Minimize window if thumb and pinky are close
                thumb_pinky_distance = calculate_distance(
                    (thumb_tip.x, thumb_tip.y), (pinky_tip.x, pinky_tip.y)
                )
                if thumb_pinky_distance < 0.02:
                    minimize_window()
                    cv2.putText(frame, "Window Minimized", (10, 250), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2)


    # Display the frame
    cv2.putText(frame, f"Mode: {current_mode}", (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
    cv2.imshow("Voice and Gesture-Based Control", frame)

    # Check for voice command
    if cv2.waitKey(1) & 0xFF == ord('v'):  # Press 'v' to activate voice command
        process_voice_command()

    # Exit on 'ESC'
    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()
