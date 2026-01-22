import cv2
import mediapipe as mp
import serial
import serial.tools.list_ports
import time
import numpy as np

# ------------------------------
# Arduino Setup
# ------------------------------
arduino = None
arduino_ports = [p.device for p in serial.tools.list_ports.comports()]
arduino_port_name = "None"

if arduino_ports:
    print("Available Arduino/Serial ports:")
    for i, port in enumerate(arduino_ports):
        print(f"{i}: {port}")
else:
    print("No serial ports detected.")

use_arduino = input("Connect Arduino? (y/n): ").strip().lower()
if use_arduino == 'y' and arduino_ports:
    port_index = input(f"Enter Arduino port index (0-{len(arduino_ports)-1}): ").strip()
    try:
        arduino_port = arduino_ports[int(port_index)]
        arduino = serial.Serial(port=arduino_port, baudrate=9600, timeout=1)
        arduino_port_name = arduino_port
        time.sleep(2)
        # Ensure all LEDs OFF at Arduino startup
        if arduino:
            arduino.write(bytearray([0, 0, 0, 0, 0]))
        print(f"Arduino connected on {arduino_port}")
    except Exception as e:
        print(f"Error connecting Arduino: {e}. Continuing without Arduino...")
else:
    print("Skipping Arduino connection.")

# ------------------------------
# Camera Selection
# ------------------------------
def list_cameras(max_cams=5):
    cams = []
    for i in range(max_cams):
        cap = cv2.VideoCapture(i, cv2.CAP_DSHOW)
        if cap.isOpened():
            ret, _ = cap.read()
            if ret:
                cams.append(i)
        cap.release()
    return cams

available_cams = list_cameras()
cam_index = 0
if available_cams:
    print("Available cameras:")
    for i, cam in enumerate(available_cams):
        print(f"{i}: Camera {cam}")
    cam_choice = input(f"Select camera index (0-{len(available_cams)-1}): ").strip()
    cam_index = available_cams[int(cam_choice)]

cap = cv2.VideoCapture(cam_index, cv2.CAP_DSHOW)
if not cap.isOpened():
    print("Camera could not be opened.")
    cap = None

# ------------------------------
# Mediapipe Setup
# ------------------------------
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
) if cap else None
mp_drawing = mp.solutions.drawing_utils

# ------------------------------
# Finger Detection
# ------------------------------
def detect_fingers(hand_landmarks, hand_label):
    finger_tips = [8, 12, 16, 20]  # Index, Middle, Ring, Pinky
    thumb_tip = 4
    finger_states = [0, 0, 0, 0, 0]

    # Hand width for dynamic threshold
    wrist = hand_landmarks.landmark[0]
    index_mcp = hand_landmarks.landmark[5]
    hand_width = abs(index_mcp.x - wrist.x)

    # Thumb
    if hand_label == 'Right':
        if hand_landmarks.landmark[thumb_tip].x < hand_landmarks.landmark[thumb_tip - 1].x - hand_width*0.1:
            finger_states[0] = 1
    else:  # Left hand
        if hand_landmarks.landmark[thumb_tip].x > hand_landmarks.landmark[thumb_tip - 1].x + hand_width*0.1:
            finger_states[0] = 1

    # Other fingers (vertical)
    for idx, tip in enumerate(finger_tips):
        if hand_landmarks.landmark[tip].y < hand_landmarks.landmark[tip - 2].y - 0.02:
            finger_states[idx + 1] = 1

    return finger_states

# ------------------------------
# Exit Button
# ------------------------------
exit_clicked = False
button_pos = (10, 10)
button_radius = 30
def mouse_callback(event, x, y, flags, param):
    global exit_clicked
    if event == cv2.EVENT_LBUTTONDOWN:
        bx, by, br = param
        if (x - (bx+br))**2 + (y - (by+br))**2 <= br**2:
            exit_clicked = True

# ------------------------------
# Main Loop
# ------------------------------
if cap:
    cv2.namedWindow('Hand Tracking')
    cv2.setMouseCallback('Hand Tracking', mouse_callback, param=(button_pos[0], button_pos[1], button_radius))

    while True:
        success, image = cap.read()
        if not success:
            cv2.waitKey(10)
            continue

        image = cv2.flip(image, 1)
        h, w, _ = image.shape
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        results = hands.process(image_rgb)

        finger_states = [0,0,0,0,0]
        hand_label = "None"

        # ------------------------------
        # Detect hand and send LED data
        # ------------------------------
        if results.multi_hand_landmarks:
            for hand_landmarks, handedness in zip(results.multi_hand_landmarks, results.multi_handedness):
                hand_label = handedness.classification[0].label  # "Right" or "Left"
                mp_drawing.draw_landmarks(
                    image,
                    hand_landmarks,
                    mp_hands.HAND_CONNECTIONS,
                    mp_drawing.DrawingSpec(color=(0,255,255), thickness=2, circle_radius=4),
                    mp_drawing.DrawingSpec(color=(0,128,255), thickness=2)
                )
                finger_states = detect_fingers(hand_landmarks, hand_label)

                # Send finger states to Arduino
                if arduino:
                    try:
                        arduino.write(bytearray(finger_states))
                    except Exception as e:
                        print(f"Error sending to Arduino: {e}")
        else:
            # No hand detected → auto turn off LEDs
            finger_states = [0,0,0,0,0]
            if arduino:
                try:
                    arduino.write(bytearray(finger_states))
                except Exception as e:
                    print(f"Error sending to Arduino: {e}")

        # ------------------------------
        # Glow/Gradient on Raised Fingers
        # ------------------------------
        tip_ids = [4, 8, 12, 16, 20]
        if results.multi_hand_landmarks:
            hand_landmarks = results.multi_hand_landmarks[0]
            for i, tip in enumerate(tip_ids):
                if finger_states[i]:
                    x = int(hand_landmarks.landmark[tip].x * w)
                    y = int(hand_landmarks.landmark[tip].y * h)
                    for r in range(12, 25, 4):
                        cv2.circle(image, (x, y), r, (0,255,0), 2)

        # ------------------------------
        # Draw Circular Exit Button
        # ------------------------------
        cv2.circle(image, (button_pos[0]+button_radius, button_pos[1]+button_radius), button_radius, (0,0,255), -1)
        cv2.putText(image, 'X', (button_pos[0]+button_radius-12, button_pos[1]+button_radius+8),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (255,255,255), 2)

        # ------------------------------
        # Status Overlay
        # ------------------------------
        panel_h, panel_w = 100, 260
        overlay = image.copy()
        cv2.rectangle(overlay, (w-panel_w-10,10), (w-10,10+panel_h), (50,50,50), -1)
        alpha = 0.6
        cv2.addWeighted(overlay, alpha, image, 1-alpha, 0, image)

        cv2.putText(image, f"Camera: {cam_index}", (w-panel_w, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255,255,255), 1)
        cv2.putText(image, f"Arduino: {arduino_port_name}", (w-panel_w, 55),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255,255,255), 1)
        cv2.putText(image, f"Hand-mode: {hand_label}", (w-panel_w, 80),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0,255,255), 1)
        cv2.putText(image, f"Fingers: {finger_states}", (w-panel_w, 105),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0,255,0), 1)

        # ------------------------------
        # Draw LED indicators at bottom
        # ------------------------------
        for i, state in enumerate(finger_states):
            color = (0,255,0) if state else (50,50,50)
            cv2.circle(image, (50 + i*40, h-30), 15, color, -1)

        cv2.imshow('Hand Tracking', image)

        # Exit conditions
        key = cv2.waitKey(5) & 0xFF
        if key == 27 or exit_clicked:
            break

        # Window close button handling
        if cv2.getWindowProperty('Hand Tracking', cv2.WND_PROP_VISIBLE) < 1:
            break

# ------------------------------
# Cleanup
# ------------------------------
if cap:
    cap.release()
    cv2.destroyAllWindows()
if arduino:
    arduino.write(bytearray([0,0,0,0,0]))  # Turn off all LEDs at program exit
    arduino.close()
    print("Arduino connection closed.")
print("Program terminated.")
