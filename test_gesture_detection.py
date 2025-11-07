#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gesture Detection Test Script
Author: Anand Pillai
Description: Test gesture recognition without ESP32/robotic arm
             Shows detected gestures in real-time with visual feedback
"""

import csv
import copy
import itertools
import cv2 as cv
import numpy as np
import mediapipe as mp

from utils import CvFpsCalc
from model import KeyPointClassifier

# ========================== CONFIGURATION ====================================
GESTURE_NAMES = {
    0: "Open 🖐",
    1: "Close ✊", 
    2: "ThumbsUp 👍",
    3: "ThumbsDown 👎",
    4: "IndexUp ☝️",
    5: "IndexDown 👇",
    6: "PeaceLeft ✌️",
    7: "PeaceRight ✌️"
}

GESTURE_COLORS = {
    0: (0, 255, 0),      # Green - Open
    1: (0, 0, 255),      # Red - Close
    2: (255, 200, 0),    # Cyan - ThumbsUp
    3: (0, 165, 255),    # Orange - ThumbsDown
    4: (255, 0, 255),    # Magenta - IndexUp
    5: (255, 255, 0),    # Yellow - IndexDown
    6: (180, 105, 255),  # Pink - PeaceLeft
    7: (203, 192, 255)   # Light Pink - PeaceRight
}

# ========================== MAIN FUNCTION ====================================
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
    
    # Initialize gesture classifier
    keypoint_classifier = KeyPointClassifier()
    
    # Load gesture labels
    with open('model/keypoint_classifier/keypoint_classifier_label.csv', encoding='utf-8-sig') as f:
        keypoint_classifier_labels = [row[0] for row in csv.reader(f)]
    
    # Initialize FPS calculator
    cvFpsCalc = CvFpsCalc(buffer_len=10)
    
    # Open camera
    cap = cv.VideoCapture(0)
    cap.set(cv.CAP_PROP_FRAME_WIDTH, 960)
    cap.set(cv.CAP_PROP_FRAME_HEIGHT, 540)
    
    print("="*70)
    print("GESTURE DETECTION TEST")
    print("="*70)
    print("\nInstructions:")
    print("  - Show your hand to the camera")
    print("  - Perform different gestures")
    print("  - Watch the detected gesture name and confidence")
    print("  - Press ESC to quit")
    print("\nGestures:")
    for idx, name in GESTURE_NAMES.items():
        print(f"  [{idx}] {name}")
    print("="*70 + "\n")
    
    # Gesture history for stability
    gesture_history = []
    history_size = 5
    
    while True:
        fps = cvFpsCalc.get()
        
        # Read frame
        ret, image = cap.read()
        if not ret:
            break
        
        # Flip horizontally
        image = cv.flip(image, 1)
        debug_image = copy.deepcopy(image)
        
        # Convert to RGB for MediaPipe
        image_rgb = cv.cvtColor(image, cv.COLOR_BGR2RGB)
        results = hands.process(image_rgb)
        
        gesture_label = "No Hand Detected"
        gesture_id = -1
        confidence = 0.0
        
        # Process hand landmarks
        if results.multi_hand_landmarks is not None:
            for hand_landmarks in results.multi_hand_landmarks:
                # Draw hand landmarks
                mp_drawing.draw_landmarks(
                    debug_image,
                    hand_landmarks,
                    mp_hands.HAND_CONNECTIONS,
                    mp_drawing.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=4),
                    mp_drawing.DrawingSpec(color=(255, 0, 0), thickness=2)
                )
                
                # Calculate and process landmarks
                landmark_list = calc_landmark_list(debug_image, hand_landmarks)
                pre_processed_list = pre_process_landmark(landmark_list)
                
                # Get confidence scores
                confidences = get_confidence_scores(keypoint_classifier, pre_processed_list)
                
                # Classify gesture
                gesture_id = np.argmax(confidences)
                gesture_label = keypoint_classifier_labels[gesture_id]
                confidence = confidences[gesture_id]
                
                # Add to history for smoothing
                gesture_history.append(gesture_id)
                if len(gesture_history) > history_size:
                    gesture_history.pop(0)
                
                # Use most common gesture in history
                if len(gesture_history) >= 3:
                    most_common = max(set(gesture_history), key=gesture_history.count)
                    gesture_id = most_common
                    gesture_label = keypoint_classifier_labels[gesture_id]
                    confidence = confidences[gesture_id]
        else:
            gesture_history.clear()
        
        # Get all confidences if hand was detected
        all_confidences = None
        if results.multi_hand_landmarks is not None:
            all_confidences = confidences
        
        # Draw UI
        draw_ui(debug_image, gesture_id, gesture_label, confidence, all_confidences, fps)
        
        # Display
        cv.imshow('Gesture Detection Test', debug_image)
        
        # Handle keyboard
        key = cv.waitKey(1)
        if key == 27:  # ESC
            break
    
    cap.release()
    cv.destroyAllWindows()
    hands.close()
    print("\n[INFO] Test completed!")


# ========================== CONFIDENCE FUNCTION ==============================
def get_confidence_scores(classifier, landmark_list):
    """Get confidence scores for all gestures"""
    # Get the interpreter
    interpreter = classifier.interpreter
    input_details = classifier.input_details
    output_details = classifier.output_details
    
    # Set input
    interpreter.set_tensor(
        input_details[0]['index'],
        np.array([landmark_list], dtype=np.float32)
    )
    
    # Run inference
    interpreter.invoke()
    
    # Get output (probabilities)
    result = interpreter.get_tensor(output_details[0]['index'])
    probabilities = np.squeeze(result)
    
    return probabilities


# ========================== UI DRAWING FUNCTIONS =============================
def draw_ui(image, gesture_id, gesture_label, confidence, all_confidences, fps):
    """Draw UI elements on the image"""
    h, w = image.shape[:2]
    
    # Semi-transparent overlay for text background
    overlay = image.copy()
    
    # Top bar background
    cv.rectangle(overlay, (0, 0), (w, 150), (0, 0, 0), -1)
    cv.addWeighted(overlay, 0.6, image, 0.4, 0, image)
    
    # Draw gesture name
    if gesture_id >= 0:
        color = GESTURE_COLORS.get(gesture_id, (255, 255, 255))
        full_name = GESTURE_NAMES.get(gesture_id, gesture_label)
        
        # Confidence color based on score
        if confidence >= 0.7:
            conf_color = (0, 255, 0)  # Green
        elif confidence >= 0.5:
            conf_color = (0, 255, 255)  # Yellow
        else:
            conf_color = (0, 0, 255)  # Red
        
        # Large gesture name
        cv.putText(image, full_name, (10, 50),
                  cv.FONT_HERSHEY_SIMPLEX, 1.5, color, 3, cv.LINE_AA)
        
        # Confidence percentage - LARGE AND CLEAR
        cv.putText(image, f"Confidence: {confidence*100:.1f}%", (10, 100),
                  cv.FONT_HERSHEY_SIMPLEX, 1.0, conf_color, 2, cv.LINE_AA)
        
        # Warning if low confidence
        if confidence < 0.7:
            cv.putText(image, "LOW CONFIDENCE!", (10, 135),
                      cv.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2, cv.LINE_AA)
    else:
        cv.putText(image, gesture_label, (10, 50),
                  cv.FONT_HERSHEY_SIMPLEX, 1.2, (100, 100, 100), 2, cv.LINE_AA)
    
    # FPS counter
    cv.putText(image, f"FPS: {fps:.1f}", (w - 150, 40),
              cv.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2, cv.LINE_AA)
    
    # Instructions
    cv.putText(image, "Press ESC to exit", (10, h - 20),
              cv.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1, cv.LINE_AA)
    
    # All confidence scores on the right side
    if all_confidences is not None:
        scores_x = w - 280
        scores_y_start = 180
        
        # Semi-transparent background for scores
        overlay = image.copy()
        cv.rectangle(overlay, (scores_x - 10, scores_y_start - 30), 
                    (w - 10, scores_y_start + 270), (0, 0, 0), -1)
        cv.addWeighted(overlay, 0.7, image, 0.3, 0, image)
        
        cv.putText(image, "All Confidence Scores:", (scores_x, scores_y_start - 5),
                  cv.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2, cv.LINE_AA)
        
        # Sort by confidence
        sorted_indices = np.argsort(all_confidences)[::-1]
        
        for idx, gid in enumerate(sorted_indices):
            y_pos = scores_y_start + 25 + (idx * 30)
            score = all_confidences[gid]
            name = GESTURE_NAMES.get(gid, f"Gesture {gid}")
            
            # Color based on confidence
            if gid == gesture_id:
                text_color = (0, 255, 0)  # Green for top prediction
            elif score > 0.3:
                text_color = (0, 255, 255)  # Yellow for high scores
            else:
                text_color = (150, 150, 150)  # Gray for low scores
            
            # Draw confidence bar
            bar_width = int(score * 200)
            if bar_width > 0:
                cv.rectangle(image, (scores_x, y_pos - 15), 
                           (scores_x + bar_width, y_pos - 8), text_color, -1)
            
            # Draw text
            cv.putText(image, f"{name}", (scores_x, y_pos),
                      cv.FONT_HERSHEY_SIMPLEX, 0.45, text_color, 1, cv.LINE_AA)
            cv.putText(image, f"{score*100:.1f}%", (scores_x + 210, y_pos),
                      cv.FONT_HERSHEY_SIMPLEX, 0.45, text_color, 1, cv.LINE_AA)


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
    """Normalize landmarks relative to wrist"""
    temp_landmark_list = copy.deepcopy(landmark_list)
    
    # Convert to relative coordinates
    base_x, base_y = temp_landmark_list[0]
    for index, landmark_point in enumerate(temp_landmark_list):
        temp_landmark_list[index][0] -= base_x
        temp_landmark_list[index][1] -= base_y
    
    # Flatten
    temp_landmark_list = list(itertools.chain.from_iterable(temp_landmark_list))
    
    # Normalize
    max_value = max(list(map(abs, temp_landmark_list))) if temp_landmark_list else 1
    temp_landmark_list = [n / max_value for n in temp_landmark_list]
    
    return temp_landmark_list


if __name__ == '__main__':
    main()
