#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Improved Gesture Data Collection with Real-time Feedback
Shows you EXACTLY what the model will see during training
"""

import csv
import copy
import itertools
import cv2 as cv
import mediapipe as mp
import numpy as np
import os

# ========================== CONFIGURATION ====================================
GESTURES = [
    "0: Open (🖐 All 5 fingers SPREAD WIDE)",
    "1: Close (✊ TIGHT fist, thumb wrapped)",
    "2: ThumbsUp (👍 ONLY thumb up, rest DOWN)",
    "3: ThumbsDown (👎 ONLY thumb down, rest CLOSED)",
    "4: IndexUp (☝️ ONLY index pointing UP)",
    "5: IndexDown (👇 ONLY index pointing DOWN)",
    "6: PeaceLeft (✌️ Index+Middle in V, tilted LEFT)",
    "7: PeaceRight (✌️ Index+Middle in V, tilted RIGHT)"
]

CSV_FILE = 'model/keypoint_classifier/keypoint.csv'
TARGET_SAMPLES = 150  # Per gesture

# ========================== MAIN ============================================
def main():
    # Initialize MediaPipe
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
    
    mode = 'neutral'
    samples_this_session = 0
    
    # Check existing samples
    existing_counts = count_existing_samples()
    
    print("=" * 70)
    print("IMPROVED GESTURE DATA COLLECTION")
    print("=" * 70)
    print("\n🎯 CRITICAL RULES FOR GOOD DATA:")
    print("  1. Make gestures EXAGGERATED and CLEAR")
    print("  2. Keep hand CENTERED in frame")
    print("  3. Stay ~40cm from camera (arm's length)")
    print("  4. Ensure GOOD LIGHTING on your hand")
    print("  5. Use PLAIN background (not busy)")
    print("\n📋 For EACH gesture:")
    print("  • Press number (0-7) to select gesture")
    print("  • Make the gesture EXACTLY as described")
    print("  • Press 'k' to save sample")
    print("  • Vary: slight angles, positions, distances")
    print("  • Target: 150 samples per gesture")
    print("\n🔴 MAKE GESTURES DISTINCT:")
    for gesture in GESTURES:
        print(f"  {gesture}")
    print("\nExisting samples:")
    for gid, count in existing_counts.items():
        status = "✓" if count >= TARGET_SAMPLES else f"Need {TARGET_SAMPLES - count} more"
        print(f"  [{gid}]: {count} samples - {status}")
    print("\nControls: 0-7=select, 'k'=save, 'c'=clear all, 'n'=neutral, ESC=quit")
    print("=" * 70 + "\n")
    
    while True:
        ret, image = cap.read()
        if not ret:
            break
        
        image = cv.flip(image, 1)
        debug_image = copy.deepcopy(image)
        
        key = cv.waitKey(10)
        if key == 27:  # ESC
            break
        
        # Mode selection
        if 48 <= key <= 55:  # Keys '0' to '7'
            mode = key - 48
            samples_this_session = 0
            existing = existing_counts.get(mode, 0)
            print(f"\n[MODE] Gesture {mode}: {GESTURES[mode]}")
            print(f"       Existing: {existing}, Need: {TARGET_SAMPLES - existing} more")
        
        if key == ord('n'):
            mode = 'neutral'
            print("\n[MODE] Neutral")
        
        if key == ord('c'):
            response = input("\n⚠️  Clear ALL data and start fresh? (yes/no): ")
            if response.lower() == 'yes':
                open(CSV_FILE, 'w').close()
                existing_counts = {}
                print("✓ All data cleared!")
        
        # Convert to RGB
        image_rgb = cv.cvtColor(image, cv.COLOR_BGR2RGB)
        results = hands.process(image_rgb)
        
        # Process hand
        if results.multi_hand_landmarks is not None:
            for hand_landmarks in results.multi_hand_landmarks:
                # Draw landmarks
                mp_drawing.draw_landmarks(
                    debug_image,
                    hand_landmarks,
                    mp_hands.HAND_CONNECTIONS,
                    mp_drawing.DrawingSpec(color=(0, 255, 0), thickness=3, circle_radius=4),
                    mp_drawing.DrawingSpec(color=(255, 0, 0), thickness=3)
                )
                
                landmark_list = calc_landmark_list(debug_image, hand_landmarks)
                
                # Save when 'k' pressed
                if key == ord('k') and mode != 'neutral':
                    pre_processed = pre_process_landmark(landmark_list)
                    logging_csv(mode, pre_processed)
                    samples_this_session += 1
                    existing_counts[mode] = existing_counts.get(mode, 0) + 1
                    
                    remaining = TARGET_SAMPLES - existing_counts[mode]
                    print(f"  ✓ Saved! Session: {samples_this_session}, "
                          f"Total: {existing_counts[mode]}, "
                          f"Remaining: {max(0, remaining)}")
                
                # Draw hand quality indicators
                draw_hand_quality(debug_image, hand_landmarks, landmark_list)
        
        # Draw UI
        draw_ui(debug_image, mode, samples_this_session, existing_counts)
        
        cv.imshow('Improved Data Collection', debug_image)
    
    cap.release()
    cv.destroyAllWindows()
    
    print("\n" + "=" * 70)
    print("COLLECTION COMPLETE")
    print("=" * 70)
    print("\nFinal counts:")
    final_counts = count_existing_samples()
    total = 0
    all_good = True
    for gid in range(8):
        count = final_counts.get(gid, 0)
        total += count
        status = "✓ Good" if count >= TARGET_SAMPLES else "⚠️  Need more"
        print(f"  [{gid}]: {count:3d} samples - {status}")
        if count < TARGET_SAMPLES:
            all_good = False
    
    print(f"\nTotal samples: {total}")
    
    if all_good:
        print("\n✓ All gestures have enough samples!")
        print("✓ Ready to train!")
        print("\nNext step:")
        print("  jupyter notebook keypoint_classification_EN.ipynb")
    else:
        print("\n⚠️  Some gestures need more samples")
        print("   Run this script again to collect more")


# ========================== UTILITY FUNCTIONS ================================
def count_existing_samples():
    """Count existing samples per gesture"""
    counts = {}
    try:
        with open(CSV_FILE, 'r') as f:
            for line in f:
                if line.strip():
                    gid = int(line.split(',')[0])
                    counts[gid] = counts.get(gid, 0) + 1
    except FileNotFoundError:
        pass
    return counts


def draw_hand_quality(image, landmarks, landmark_list):
    """Draw quality indicators"""
    h, w = image.shape[:2]
    
    # Check if hand is centered
    wrist = landmark_list[0]
    center_x, center_y = w // 2, h // 2
    dist_from_center = np.sqrt((wrist[0] - center_x)**2 + (wrist[1] - center_y)**2)
    
    # Check hand size (distance between wrist and middle finger tip)
    wrist_pos = landmark_list[0]
    middle_tip = landmark_list[12]
    hand_size = np.sqrt((middle_tip[0] - wrist_pos[0])**2 + 
                        (middle_tip[1] - wrist_pos[1])**2)
    
    # Quality indicators
    y_pos = h - 120
    
    # Centering
    if dist_from_center < 150:
        cv.putText(image, "✓ Centered", (10, y_pos),
                  cv.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
    else:
        cv.putText(image, "⚠ Center your hand", (10, y_pos),
                  cv.FONT_HERSHEY_SIMPLEX, 0.6, (0, 165, 255), 2)
    
    # Size/distance
    y_pos += 25
    if 150 < hand_size < 300:
        cv.putText(image, "✓ Good distance", (10, y_pos),
                  cv.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
    elif hand_size >= 300:
        cv.putText(image, "⚠ Too close", (10, y_pos),
                  cv.FONT_HERSHEY_SIMPLEX, 0.6, (0, 165, 255), 2)
    else:
        cv.putText(image, "⚠ Too far", (10, y_pos),
                  cv.FONT_HERSHEY_SIMPLEX, 0.6, (0, 165, 255), 2)


def draw_ui(image, mode, session_count, existing_counts):
    """Draw UI overlay"""
    h, w = image.shape[:2]
    
    # Semi-transparent top bar
    overlay = image.copy()
    cv.rectangle(overlay, (0, 0), (w, 100), (0, 0, 0), -1)
    cv.addWeighted(overlay, 0.7, image, 0.3, 0, image)
    
    if mode != 'neutral':
        gesture_desc = GESTURES[mode]
        remaining = TARGET_SAMPLES - existing_counts.get(mode, 0)
        
        cv.putText(image, f"Recording: {gesture_desc}", (10, 35),
                  cv.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2, cv.LINE_AA)
        cv.putText(image, f"Session: {session_count} | Total: {existing_counts.get(mode, 0)} | Need: {max(0, remaining)}", 
                  (10, 70),
                  cv.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1, cv.LINE_AA)
        cv.putText(image, "Press 'k' to SAVE", (10, 95),
                  cv.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2, cv.LINE_AA)
    else:
        cv.putText(image, "Press 0-7 to select gesture", (10, 50),
                  cv.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255), 2, cv.LINE_AA)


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
    """Normalize landmarks"""
    temp_landmark_list = copy.deepcopy(landmark_list)
    
    base_x, base_y = temp_landmark_list[0]
    for index, landmark_point in enumerate(temp_landmark_list):
        temp_landmark_list[index][0] -= base_x
        temp_landmark_list[index][1] -= base_y
    
    temp_landmark_list = list(itertools.chain.from_iterable(temp_landmark_list))
    
    max_value = max(list(map(abs, temp_landmark_list))) if temp_landmark_list else 1
    temp_landmark_list = [n / max_value for n in temp_landmark_list]
    
    return temp_landmark_list


def logging_csv(number, landmark_list):
    """Append landmark data to CSV"""
    with open(CSV_FILE, 'a', newline="") as f:
        writer = csv.writer(f)
        writer.writerow([number, *landmark_list])


if __name__ == '__main__':
    main()
