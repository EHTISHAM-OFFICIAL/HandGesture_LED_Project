
---

## **4️⃣ Final Project Report Outline (`Project_Report.md`)**

```markdown
# Hand Gesture Controlled LED System using Python, OpenCV, MediaPipe, and Arduino

## 1. Introduction
This project demonstrates a **touchless human–computer interaction system** where hand gestures control LEDs in real-time. It uses a webcam, Python, MediaPipe, OpenCV, and Arduino.

---

## 2. Objectives
- Detect hand gestures in real time
- Identify raised fingers (Thumb, Index, Middle, Ring, Pinky)
- Communicate gestures to Arduino to control LEDs
- Display status overlay and finger glow for user feedback
- Ensure program stability for no-hand or left/right hand scenarios

---

## 3. Technologies Used
**Software:** Python 3.10, OpenCV, MediaPipe, PySerial  
**Hardware:** Arduino Uno, LEDs + resistors, Webcam  

---

## 4. System Architecture
1. Webcam captures live frames
2. OpenCV processes frames
3. MediaPipe detects 21 hand landmarks
4. Finger states computed with robust logic (supports both hands)
5. Data sent to Arduino via Serial
6. Arduino controls LEDs

---

## 5. Finger Detection
- Thumb detection **adjusted for left/right hands**
- Other fingers detected by vertical distance
- Output `[Thumb, Index, Middle, Ring, Pinky]` → `1`=raised, `0`=down

---

## 6. Arduino Communication
- Optional: user can select Arduino port
- Sends 5-byte array representing finger states
- Arduino lights LEDs accordingly

---

## 7. GUI & Status
- Glow effect on raised fingers
- LED indicators at bottom
- Exit button and ESC key
- Overlay shows camera index, Arduino port, hand-mode, and finger states

---

## 8. Problems Faced & Solutions
1. **Left hand thumb detection:** fixed using `handedness` from MediaPipe  
2. **Webcam crashes:** forced `cv2.CAP_DSHOW` backend  
3. **Package issues:** resolved with `requirements.txt`  
4. **Arduino communication errors:** handled exceptions and optional connection

---

## 9. Final Outcome
- Stable hand tracking for both hands
- Accurate finger detection including thumbs
- Real-time glow effect and LED control
- Clickable exit button + window close handling
- Robust against frame drops and device errors

---

## 10. Applications
- Touchless control systems
- Smart home automation
- Robotics
- Assistive technology
- HCI research

---

## 11. Future Improvements
- Dynamic glow effect/pulsing for visual feedback
- Gesture-based toggles
- Multi-hand tracking
- Wireless Arduino communication
