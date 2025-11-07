# 🤖 Gesture-Controlled Acebott 4DOF Robotic Arm

Control your Acebott 4DOF robotic arm using 8 hand gestures detected via your laptop's camera! This project uses MediaPipe for hand tracking, TensorFlow Lite for gesture classification, and ESP32 for wireless servo control.

## Demo Video

[https://github.com/anandPILLAI04/Gesture_controlled_robotic_arm/issues/1#issue-3600485281
](https://private-user-images.githubusercontent.com/129036732/511353610-b458bada-6d29-4f0b-811e-63f5ed26b88d.mp4?jwt=eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJpc3MiOiJnaXRodWIuY29tIiwiYXVkIjoicmF3LmdpdGh1YnVzZXJjb250ZW50LmNvbSIsImtleSI6ImtleTUiLCJleHAiOjE3NjI1MjQ2NTksIm5iZiI6MTc2MjUyNDM1OSwicGF0aCI6Ii8xMjkwMzY3MzIvNTExMzUzNjEwLWI0NThiYWRhLTZkMjktNGYwYi04MTFlLTYzZjVlZDI2Yjg4ZC5tcDQ_WC1BbXotQWxnb3JpdGhtPUFXUzQtSE1BQy1TSEEyNTYmWC1BbXotQ3JlZGVudGlhbD1BS0lBVkNPRFlMU0E1M1BRSzRaQSUyRjIwMjUxMTA3JTJGdXMtZWFzdC0xJTJGczMlMkZhd3M0X3JlcXVlc3QmWC1BbXotRGF0ZT0yMDI1MTEwN1QxNDA1NTlaJlgtQW16LUV4cGlyZXM9MzAwJlgtQW16LVNpZ25hdHVyZT05NzFkMTRhZWU4N2YzN2MwODVmN2NmNzllZWViZTMyNDk1OWM0Y2I4MzAyMzRiYTUwNDllNWZmM2U1YzIzNjM2JlgtQW16LVNpZ25lZEhlYWRlcnM9aG9zdCJ9.K9rCBRGHaVOE3eiRfpNZxvygSGGpxg3_h8eT8wS9RKg)
## 📋 Features

- **8 Hand Gestures** for complete arm control
- **Real-time Detection** using MediaPipe
- **Wireless Control** via WiFi/TCP to ESP32
- **Visual Feedback** with hand landmark overlay
- **Auto-reconnect** on connection loss
- **Easy Training** with custom data collection tool

## 🎯 Gesture Mapping

| Gesture | Symbol | Control Action |
|---------|--------|----------------|
| **Open** | 🖐 | Open claw |
| **Close** | ✊ | Close claw |
| **ThumbsUp** | 👍 | Shoulder up |
| **ThumbsDown** | 👎 | Shoulder down |
| **IndexUp** | ☝️ | Elbow up |
| **IndexDown** | 👇 | Elbow down |
| **PeaceLeft** | ✌️ | Chassis rotate left |
| **PeaceRight** | ✌️ | Chassis rotate right |

## 🛠️ Hardware Requirements

- **Acebott 4DOF Robotic Arm** (with 4 servos)
- **ESP32 Development Board**
- **Laptop with webcam**
- **WiFi network** (for ESP32-laptop communication)

## 📦 Software Requirements

### Python Dependencies
```bash
pip install opencv-python mediapipe tensorflow numpy
```

### Arduino Requirements
- **Arduino IDE** (1.8.x or 2.x)
- **ESP32 Board Support** (via Board Manager)
- **ESP32Servo Library** (via Library Manager)

## 🚀 Quick Start Guide

### Step 1: Prepare the Dataset

First, you need to collect training data for all 8 gestures:

```bash
python collect_gesture_data.py
```

**Instructions:**
1. The camera window will open
2. Press **0-7** to select which gesture to record
3. Perform the gesture in front of the camera
4. Press **'k'** repeatedly to save samples (collect 100-200 samples per gesture)
5. Press **'n'** to return to neutral mode
6. Repeat for all 8 gestures
7. Press **ESC** when done

**Tips for good training data:**
- Record in various lighting conditions
- Vary hand positions slightly
- Keep hand clearly visible
- Record from different angles

### Step 2: Train the Model

Open and run the Jupyter notebook:

```bash
jupyter notebook keypoint_classification_EN.ipynb
```

**Execute all cells** to:
1. Load the collected gesture data
2. Train the neural network
3. Convert to TensorFlow Lite format
4. Save the model as `keypoint_classifier.tflite`

The training should achieve **>95% accuracy** with good data.

### Step 3: Setup ESP32

1. **Open Arduino IDE** and load `ESP32_RoboticArm.ino`

2. **Configure WiFi** (lines 11-12):
   ```cpp
   const char* ssid = "YOUR_WIFI_SSID";
   const char* password = "YOUR_WIFI_PASSWORD";
   ```

3. **Verify servo pins** match your wiring (lines 21-24):
   ```cpp
   const int CHASSIS_PIN = 13;
   const int SHOULDER_PIN = 12;
   const int ELBOW_PIN = 14;
   const int CLAW_PIN = 27;
   ```

4. **Adjust servo limits** if needed (lines 31-34)

5. **Upload to ESP32**

6. **Open Serial Monitor** (115200 baud) and note the **IP address**

### Step 4: Configure Python Script

Edit `gesture_control.py` (line 27):

```python
ESP32_IP = "10.179.138.157"  # Replace with your ESP32's IP
```

### Step 5: Run Gesture Control!

```bash
python gesture_control.py
```

**What you'll see:**
- Camera feed with hand landmarks overlay
- Current gesture detected
- ESP32 connection status
- Last command sent
- FPS counter

**Controls:**
- Perform gestures to control the arm
- Press **ESC** to quit

## 🔧 Troubleshooting

### Camera Issues
```bash
# Test camera access
python -c "import cv2; cap = cv2.VideoCapture(0); print('Camera OK' if cap.isOpened() else 'Camera Error')"
```

### ESP32 Connection Issues

1. **Check IP address**: Verify ESP32 IP in Serial Monitor
2. **Ping test**: `ping <ESP32_IP>` from terminal
3. **Firewall**: Ensure port 8080 is not blocked
4. **Same network**: ESP32 and laptop must be on same WiFi

### Gesture Recognition Issues

1. **Poor accuracy**: Collect more training data
2. **Wrong gestures**: Retrain model with better samples
3. **Slow detection**: Reduce camera resolution
4. **Lighting**: Ensure good lighting on your hand

### Servo Issues

1. **No movement**: Check servo wiring and power supply
2. **Jittery movement**: Adjust `MOVE_INCREMENT` in Arduino code
3. **Limited range**: Modify servo limits in Arduino code

## 📁 Project Structure

```
Robotic_arm/
├── gesture_control.py              # Main control script
├── collect_gesture_data.py         # Data collection tool
├── keypoint_classification_EN.ipynb # Training notebook
├── ESP32_RoboticArm.ino            # ESP32 firmware
├── model/
│   └── keypoint_classifier/
│       ├── keypoint_classifier.py
│       ├── keypoint_classifier.tflite  # Trained model
│       ├── keypoint_classifier_label.csv
│       └── keypoint.csv            # Training data
└── utils/
    └── cvfpscalc.py
```

## 🎛️ Customization

### Change Movement Speed

**Python side** (gesture_control.py, line 28):
```python
COMMAND_INTERVAL = 0.2  # Seconds between commands (lower = faster)
```

**ESP32 side** (ESP32_RoboticArm.ino, line 43):
```cpp
const int MOVE_INCREMENT = 5;  # Degrees per command (higher = faster)
```

### Add New Gestures

1. Add gesture name to `keypoint_classifier_label.csv`
2. Update `NUM_CLASSES` in training notebook
3. Collect data for new gesture
4. Retrain model
5. Add mapping in `gesture_control.py` GESTURE_TO_COMMAND dict
6. Add command handler in ESP32 code

### Adjust Servo Limits

Edit ESP32 code (lines 31-34):
```cpp
ServoLimits chassisLimits = {0, 180};
ServoLimits shoulderLimits = {20, 160};
ServoLimits elbowLimits = {20, 160};
ServoLimits clawLimits = {30, 90};
```

## 📊 Performance Tips

- **CPU Usage**: Close unnecessary applications
- **Latency**: Use 5GHz WiFi if available
- **Accuracy**: Train with diverse hand positions
- **Stability**: Ensure stable camera mount

## 🔒 Safety Notes

⚠️ **Important:**
- Test servo movements in a **clear area**
- Keep fingers away from **moving parts**
- Use appropriate **power supply** for servos
- Add **emergency stop** if needed (e.g., spacebar in Python)

## 📝 License

This project is open source. Feel free to modify and adapt for your needs.

## 🤝 Contributing

Improvements welcome! Consider adding:
- Voice control integration
- Mobile app interface
- Inverse kinematics
- Position recording/playback
- Multiple arm coordination

## 📧 Support

If you encounter issues:
1. Check the Troubleshooting section
2. Verify all dependencies are installed
3. Ensure hardware connections are correct
4. Review Serial Monitor output from ESP32

---

**Happy gesture controlling! 🚀**

Made with ❤️ by Anand Pillai
