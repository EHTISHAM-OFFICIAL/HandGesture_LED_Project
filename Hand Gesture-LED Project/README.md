# Hand Gesture Controlled LED System

## Overview
This project demonstrates a **real-time hand gesture recognition system** using a webcam to control LEDs connected to an Arduino. The system uses Python, OpenCV, and MediaPipe for hand tracking and finger detection, and PySerial to communicate with the Arduino.

### Features
- Real-time **hand tracking** using a webcam
- Accurate **finger detection** for both hands (thumb fixed!)
- **Glow effect** for raised fingers
- **Arduino integration**: controls 5 LEDs based on finger gestures
- Clickable **exit button** & ESC key for safe exit
- **Status overlay** with camera, Arduino port, hand-mode, and finger states
- LED indicators in the Python window reflecting Arduino outputs

---

## Installation

1. Clone or download this repository.
2. Install Python 3.10+.
3. Create a virtual environment (optional but recommended):
   ```bash
   python -m venv venv
   venv\Scripts\activate      # Windows
   source venv/bin/activate   # Linux/Mac
