#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gesture-Controlled 4DOF Robotic Arm Controller
Author: Anand Pillai
Description:
 - Detects 8 gestures via Mediapipe
 - Sends continuous servo commands over TCP to ESP32
 - Includes 200 ms command rate limiter and debug output
 - Supports persistent TCP connection with auto-reconnect
"""

import csv
import copy
import itertools
import socket
import time
from collections import deque

import cv2 as cv
import numpy as np
import mediapipe as mp

from utils import CvFpsCalc
from model import KeyPointClassifier

# ========================== ESP32 CONNECTION CONFIG ==========================
ESP32_IP = "192.168.4.1"   # ESP32 IP in AP mode (will be shown in Serial Monitor)
ESP32_PORT = 8080
COMMAND_INTERVAL = 0.2  # seconds (200 ms)
RECONNECT_DELAY = 2.0   # seconds before reconnecting

# ========================== GESTURE → COMMAND MAPPING ========================
GESTURE_TO_COMMAND = {
    "Open": "CLAW_INC",          # 🖐 Open palm → claw open
    "Close": "CLAW_DEC",         # ✊ Close palm → claw close
    "ThumbsUp": "SHOULDER_DEC",  # 👍 Shoulder up
    "ThumbsDown": "SHOULDER_INC",# 👎 Shoulder down
    "IndexUp": "ELBOW_INC",      # ☝️ Elbow up
    "IndexDown": "ELBOW_DEC",    # 👇 Elbow down
    "PeaceLeft": "CHASSIS_INC",  # ✌️ Left hand → chassis left
    "PeaceRight": "CHASSIS_DEC"  # ✌️ Right hand → chassis right
}

NEUTRAL_GESTURES = ["Neutral", "None", ""]


# ========================== TCP COMMUNICATION ================================
class ESP32Connection:
    """Manages persistent TCP connection to ESP32 with auto-reconnect"""
    def __init__(self, ip, port):
        self.ip = ip
        self.port = port
        self.socket = None
        self.connected = False
        
    def connect(self):
        """Establish connection to ESP32"""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.settimeout(2.0)
            self.socket.connect((self.ip, self.port))
            self.connected = True
            print(f"[✓] Connected to ESP32 at {self.ip}:{self.port}")
            return True
        except Exception as e:
            print(f"[✗] Connection failed: {e}")
            self.connected = False
            return False
    
    def send_command(self, command):
        """Send command with automatic reconnection on failure"""
        if not self.connected:
            if not self.connect():
                return False
        
        try:
            self.socket.sendall((command + '\n').encode('utf-8'))
            print(f"[→] {command}")
            return True
        except Exception as e:
            print(f"[!] Send error: {e}. Reconnecting...")
            self.connected = False
            self.close()
            time.sleep(RECONNECT_DELAY)
            return False
    
    def close(self):
        """Close the connection"""
        if self.socket:
            try:
                self.socket.close()
            except:
                pass
        self.connected = False


# ========================== MAIN ============================================
def main():
    mp_hands = mp.solutions.hands
    hands = mp_hands.Hands(static_image_mode=False,
                           max_num_hands=1,
                           min_detection_confidence=0.7,
                           min_tracking_confidence=0.5)

    keypoint_classifier = KeyPointClassifier()
    mp_drawing = mp.solutions.drawing_utils
    cvFpsCalc = CvFpsCalc(buffer_len=10)

    with open('model/keypoint_classifier/keypoint_classifier_label.csv', encoding='utf-8-sig') as f:
        keypoint_classifier_labels = [row[0] for row in csv.reader(f)]

    cap = cv.VideoCapture(0)
    cap.set(cv.CAP_PROP_FRAME_WIDTH, 960)
    cap.set(cv.CAP_PROP_FRAME_HEIGHT, 540)

    # Initialize ESP32 connection
    esp32 = ESP32Connection(ESP32_IP, ESP32_PORT)
    esp32.connect()

    last_command = None
    last_send_time = 0

    print("[INFO] Gesture control started. Press ESC to quit.")
    print("[INFO] Available gestures:")
    for idx, label in enumerate(keypoint_classifier_labels):
        cmd = GESTURE_TO_COMMAND.get(label, "N/A")
        print(f"  [{idx}] {label} → {cmd}")

    while True:
        fps = cvFpsCalc.get()
        key = cv.waitKey(10)
        if key == 27:
            break

        ret, image = cap.read()
        if not ret:
            break

        image = cv.flip(image, 1)
        debug_image = copy.deepcopy(image)
        image = cv.cvtColor(image, cv.COLOR_BGR2RGB)
        results = hands.process(image)

        gesture_label = "Neutral"

        if results.multi_hand_landmarks is not None:
            for hand_landmarks, handedness in zip(results.multi_hand_landmarks, results.multi_handedness):
                landmark_list = calc_landmark_list(debug_image, hand_landmarks)
                pre_processed_landmark_list = pre_process_landmark(landmark_list)

                hand_sign_id = keypoint_classifier(pre_processed_landmark_list)
                gesture_label = keypoint_classifier_labels[hand_sign_id]

                # Draw hand landmarks on video
                mp_drawing.draw_landmarks(
                    debug_image,
                    hand_landmarks,
                    mp_hands.HAND_CONNECTIONS,
                    mp_drawing.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=3),
                    mp_drawing.DrawingSpec(color=(255, 0, 0), thickness=2)
                )
                
                command = GESTURE_TO_COMMAND.get(gesture_label, None)
                current_time = time.time()

                if command:
                    if (command != last_command) or (current_time - last_send_time >= COMMAND_INTERVAL):
                        if esp32.send_command(command):
                            last_command = command
                            last_send_time = current_time
                else:
                    gesture_label = "Neutral"
                    last_command = None
        else:
            gesture_label = "Neutral"
            last_command = None

        # Display info on screen
        connection_status = "Connected" if esp32.connected else "Disconnected"
        status_color = (0, 255, 0) if esp32.connected else (0, 0, 255)
        
        cv.putText(debug_image, f"Gesture: {gesture_label}", (10, 30),
                   cv.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 0), 2, cv.LINE_AA)
        cv.putText(debug_image, f"ESP32: {connection_status}", (10, 70),
                   cv.FONT_HERSHEY_SIMPLEX, 0.7, status_color, 2, cv.LINE_AA)
        if last_command:
            cv.putText(debug_image, f"Command: {last_command}", (10, 110),
                       cv.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2, cv.LINE_AA)
        cv.putText(debug_image, f"FPS: {fps:.1f}", (10, debug_image.shape[0] - 10),
                   cv.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1, cv.LINE_AA)
        
        cv.imshow('Gesture Control', debug_image)

    cap.release()
    cv.destroyAllWindows()
    esp32.close()
    print("\n[INFO] Gesture control stopped.")


# ========================== UTIL FUNCTIONS ===================================
def calc_landmark_list(image, landmarks):
    image_width, image_height = image.shape[1], image.shape[0]
    landmark_point = []
    for _, landmark in enumerate(landmarks.landmark):
        landmark_x = min(int(landmark.x * image_width), image_width - 1)
        landmark_y = min(int(landmark.y * image_height), image_height - 1)
        landmark_point.append([landmark_x, landmark_y])
    return landmark_point


def pre_process_landmark(landmark_list):
    temp_landmark_list = copy.deepcopy(landmark_list)
    base_x, base_y = temp_landmark_list[0]
    for index, landmark_point in enumerate(temp_landmark_list):
        temp_landmark_list[index][0] -= base_x
        temp_landmark_list[index][1] -= base_y
    temp_landmark_list = list(itertools.chain.from_iterable(temp_landmark_list))
    max_value = max(list(map(abs, temp_landmark_list))) if temp_landmark_list else 1
    temp_landmark_list = [n / max_value for n in temp_landmark_list]
    return temp_landmark_list


if __name__ == '__main__':
    main()