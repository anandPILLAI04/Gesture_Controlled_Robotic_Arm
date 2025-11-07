#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gesture Data Collection Tool for 8-Gesture Robotic Arm Control
Author: Anand Pillai
Description: 
 - Collect training samples for 8 hand gestures
 - Uses MediaPipe for hand landmark detection
 - Saves normalized keypoint data to CSV for model training
"""

import csv
import copy
import itertools
import cv2 as cv
import mediapipe as mp
import numpy as np

# ========================== CONFIGURATION ====================================
GESTURES = [
    "0: Open (🖐 Open palm - controls claw open)",
    "1: Close (✊ Closed fist - controls claw close)",
    "2: ThumbsUp (👍 Thumb up - shoulder up)",
    "3: ThumbsDown (👎 Thumb down - shoulder down)",
    "4: IndexUp (☝️ Index finger pointing up - elbow up)",
    "5: IndexDown (👇 Index finger pointing down - elbow down)",
    "6: PeaceLeft (✌️ Peace sign - chassis rotate left)",
    "7: PeaceRight (✌️ Peace sign - chassis rotate right)"
]

CSV_FILE = 'model/keypoint_classifier/keypoint.csv'

# ========================== MAIN FUNCTION ====================================
def main():
    # Initialize MediaPipe Hands
    mp_hands = mp.solutions.hands
    hands = mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=1,
        min_detection_confidence=0.7,
        min_tracking_confidence=0.5
    )
    
    mp_drawing = mp.solutions.drawing_utils
    
    # Open webcam
    cap = cv.VideoCapture(0)
    cap.set(cv.CAP_PROP_FRAME_WIDTH, 960)
    cap.set(cv.CAP_PROP_FRAME_HEIGHT, 540)
    
    mode = 'neutral'  # 'neutral' or 0-7 for gesture recording
    
    print("=" * 70)
    print("GESTURE DATA COLLECTION TOOL")
    print("=" * 70)
    print("\nGestures to collect:")
    for gesture in GESTURES:
        print(f"  {gesture}")
    print("\nControls:")
    print("  Press 0-7: Select gesture to record")
    print("  Press 'k': Save current hand landmarks to CSV")
    print("  Press 'n': Return to neutral mode")
    print("  Press ESC: Quit")
    print("=" * 70)
    
    while True:
        ret, image = cap.read()
        if not ret:
            break
        
        # Flip horizontally for mirror effect
        image = cv.flip(image, 1)
        debug_image = copy.deepcopy(image)
        
        # Key handling
        key = cv.waitKey(10)
        if key == 27:  # ESC
            break
        
        # Mode selection (0-7 for gestures)
        if 48 <= key <= 55:  # Keys '0' to '7'
            mode = key - 48
            print(f"\n[MODE] Recording gesture {mode}: {GESTURES[mode]}")
        
        if key == ord('n'):
            mode = 'neutral'
            print("\n[MODE] Neutral - no recording")
        
        # Convert to RGB for MediaPipe
        image_rgb = cv.cvtColor(image, cv.COLOR_BGR2RGB)
        results = hands.process(image_rgb)
        
        # Process hand landmarks
        if results.multi_hand_landmarks is not None:
            for hand_landmarks in results.multi_hand_landmarks:
                # Draw hand landmarks
                mp_drawing.draw_landmarks(
                    debug_image,
                    hand_landmarks,
                    mp_hands.HAND_CONNECTIONS,
                    mp_drawing.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=3),
                    mp_drawing.DrawingSpec(color=(255, 0, 0), thickness=2)
                )
                
                # Calculate landmark list
                landmark_list = calc_landmark_list(debug_image, hand_landmarks)
                
                # Save data when 'k' is pressed
                if key == ord('k') and mode != 'neutral':
                    pre_processed_list = pre_process_landmark(landmark_list)
                    logging_csv(mode, pre_processed_list)
                    print(f"  ✓ Saved sample for gesture {mode}")
        
        # Display mode on screen
        if mode != 'neutral':
            cv.putText(debug_image, f"Recording: {GESTURES[mode]}", (10, 30),
                      cv.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2, cv.LINE_AA)
            cv.putText(debug_image, "Press 'k' to save sample", (10, 60),
                      cv.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 1, cv.LINE_AA)
        else:
            cv.putText(debug_image, "Mode: Neutral - Press 0-7 to select gesture", (10, 30),
                      cv.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2, cv.LINE_AA)
        
        # Show frame
        cv.imshow('Gesture Data Collection', debug_image)
    
    cap.release()
    cv.destroyAllWindows()
    print("\n[INFO] Data collection complete!")
    print(f"[INFO] Training data saved to: {CSV_FILE}")
    print("[INFO] Next step: Run the training notebook to train the model")


# ========================== UTILITY FUNCTIONS ================================
def calc_landmark_list(image, landmarks):
    """Extract hand landmark coordinates"""
    image_width, image_height = image.shape[1], image.shape[0]
    landmark_point = []
    
    for _, landmark in enumerate(landmarks.landmark):
        landmark_x = min(int(landmark.x * image_width), image_width - 1)
        landmark_y = min(int(landmark.y * image_height), image_height - 1)
        landmark_point.append([landmark_x, landmark_y])
    
    return landmark_point


def pre_process_landmark(landmark_list):
    """Normalize landmarks relative to wrist (point 0)"""
    temp_landmark_list = copy.deepcopy(landmark_list)
    
    # Convert to relative coordinates
    base_x, base_y = temp_landmark_list[0]
    for index, landmark_point in enumerate(temp_landmark_list):
        temp_landmark_list[index][0] -= base_x
        temp_landmark_list[index][1] -= base_y
    
    # Flatten the list
    temp_landmark_list = list(itertools.chain.from_iterable(temp_landmark_list))
    
    # Normalize
    max_value = max(list(map(abs, temp_landmark_list))) if temp_landmark_list else 1
    temp_landmark_list = [n / max_value for n in temp_landmark_list]
    
    return temp_landmark_list


def logging_csv(number, landmark_list):
    """Append landmark data to CSV file"""
    with open(CSV_FILE, 'a', newline="") as f:
        writer = csv.writer(f)
        writer.writerow([number, *landmark_list])


if __name__ == '__main__':
    main()
