#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Quick Test Script - Verify System Setup
Author: Anand Pillai
Description: Test camera, MediaPipe, and basic gesture detection
"""

import sys
import cv2 as cv
import mediapipe as mp

def test_camera():
    """Test if camera is accessible"""
    print("Testing camera...")
    cap = cv.VideoCapture(0)
    if cap.isOpened():
        ret, frame = cap.read()
        cap.release()
        if ret:
            print("✓ Camera working")
            return True
        else:
            print("✗ Camera opened but cannot read frames")
            return False
    else:
        print("✗ Cannot open camera")
        return False

def test_mediapipe():
    """Test MediaPipe hand detection"""
    print("\nTesting MediaPipe...")
    try:
        mp_hands = mp.solutions.hands
        hands = mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.7
        )
        print("✓ MediaPipe initialized")
        hands.close()
        return True
    except Exception as e:
        print(f"✗ MediaPipe error: {e}")
        return False

def test_model():
    """Test if trained model exists"""
    print("\nTesting model...")
    import os
    model_path = 'model/keypoint_classifier/keypoint_classifier.tflite'
    if os.path.exists(model_path):
        print(f"✓ Model found: {model_path}")
        
        # Try loading it
        try:
            from model import KeyPointClassifier
            classifier = KeyPointClassifier()
            print("✓ Model loaded successfully")
            return True
        except Exception as e:
            print(f"✗ Model exists but cannot load: {e}")
            return False
    else:
        print(f"✗ Model not found at {model_path}")
        print("  → Run the training notebook first!")
        return False

def test_labels():
    """Test if labels are configured correctly"""
    print("\nTesting gesture labels...")
    import csv
    try:
        with open('model/keypoint_classifier/keypoint_classifier_label.csv', 'r') as f:
            labels = [row[0] for row in csv.reader(f)]
        
        if len(labels) == 8:
            print(f"✓ Found {len(labels)} gesture labels:")
            for i, label in enumerate(labels):
                print(f"    [{i}] {label}")
            return True
        else:
            print(f"✗ Expected 8 labels, found {len(labels)}")
            return False
    except Exception as e:
        print(f"✗ Cannot read labels: {e}")
        return False

def live_test():
    """Quick live test with camera"""
    print("\n" + "="*50)
    print("LIVE TEST - Press 'q' to quit")
    print("="*50)
    
    mp_hands = mp.solutions.hands
    hands = mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=1,
        min_detection_confidence=0.7
    )
    mp_drawing = mp.solutions.drawing_utils
    
    cap = cv.VideoCapture(0)
    
    print("\nShow your hand to the camera...")
    print("You should see hand landmarks drawn on your hand")
    
    frame_count = 0
    detection_count = 0
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        frame = cv.flip(frame, 1)
        rgb_frame = cv.cvtColor(frame, cv.COLOR_BGR2RGB)
        results = hands.process(rgb_frame)
        
        frame_count += 1
        
        if results.multi_hand_landmarks:
            detection_count += 1
            for hand_landmarks in results.multi_hand_landmarks:
                mp_drawing.draw_landmarks(
                    frame,
                    hand_landmarks,
                    mp_hands.HAND_CONNECTIONS,
                    mp_drawing.DrawingSpec(color=(0, 255, 0), thickness=2),
                    mp_drawing.DrawingSpec(color=(255, 0, 0), thickness=2)
                )
            cv.putText(frame, "Hand Detected!", (10, 30),
                      cv.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        else:
            cv.putText(frame, "No Hand Detected", (10, 30),
                      cv.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
        
        cv.putText(frame, "Press 'q' to quit", (10, frame.shape[0] - 10),
                  cv.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
        
        cv.imshow('Camera Test', frame)
        
        if cv.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap.release()
    cv.destroyAllWindows()
    hands.close()
    
    detection_rate = (detection_count / frame_count * 100) if frame_count > 0 else 0
    print(f"\nDetection rate: {detection_rate:.1f}%")
    if detection_rate > 50:
        print("✓ Hand detection working well!")
    else:
        print("⚠ Low detection rate - check lighting and camera angle")

def main():
    print("="*50)
    print("GESTURE CONTROL SYSTEM - TEST SUITE")
    print("="*50 + "\n")
    
    results = {
        "Camera": test_camera(),
        "MediaPipe": test_mediapipe(),
        "Model": test_model(),
        "Labels": test_labels()
    }
    
    print("\n" + "="*50)
    print("TEST RESULTS")
    print("="*50)
    
    for test_name, result in results.items():
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{test_name:.<20} {status}")
    
    all_passed = all(results.values())
    
    if all_passed:
        print("\n✓ All tests passed!")
        
        response = input("\nRun live camera test? (y/n): ")
        if response.lower() == 'y':
            live_test()
    else:
        print("\n✗ Some tests failed. Please fix the issues above.")
        print("\nNext steps:")
        if not results["Model"]:
            print("  1. Collect training data: python3 collect_gesture_data.py")
            print("  2. Train model: jupyter notebook keypoint_classification_EN.ipynb")
        if not results["Camera"] or not results["MediaPipe"]:
            print("  - Check camera permissions")
            print("  - Install dependencies: pip3 install -r requirements.txt")

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
    except Exception as e:
        print(f"\n\nUnexpected error: {e}")
        import traceback
        traceback.print_exc()
