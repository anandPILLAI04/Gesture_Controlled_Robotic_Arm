#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Quick script to verify collected gesture samples
"""

import csv
from collections import Counter

CSV_FILE = 'model/keypoint_classifier/keypoint.csv'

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

print("="*60)
print("GESTURE SAMPLES VERIFICATION")
print("="*60)

try:
    with open(CSV_FILE, 'r') as f:
        reader = csv.reader(f)
        samples = list(reader)
    
    if not samples:
        print("\n❌ No samples found in the CSV file!")
        print(f"   File location: {CSV_FILE}")
        print("\n   Make sure to press 'k' to save samples while running")
        print("   collect_gesture_data.py")
    else:
        # Count samples per gesture
        gesture_ids = [int(row[0]) for row in samples if row]
        counts = Counter(gesture_ids)
        
        total = len(samples)
        print(f"\n✓ Total samples collected: {total}")
        print("\nBreakdown by gesture:")
        print("-" * 60)
        
        for gesture_id in range(8):
            count = counts.get(gesture_id, 0)
            name = GESTURE_NAMES.get(gesture_id, f"Unknown ({gesture_id})")
            status = "✓" if count >= 100 else "⚠️" if count > 0 else "✗"
            
            # Visual bar
            bar = "█" * (count // 10)
            
            print(f"{status} [{gesture_id}] {name:20} {count:4} samples  {bar}")
        
        print("-" * 60)
        
        # Recommendations
        print("\nRecommendations:")
        insufficient = [gid for gid in range(8) if counts.get(gid, 0) < 100]
        missing = [gid for gid in range(8) if counts.get(gid, 0) == 0]
        
        if missing:
            print(f"  ⚠️  Missing gestures: {', '.join([str(g) for g in missing])}")
            print("     Collect samples for these gestures!")
        
        if insufficient and not missing:
            print(f"  ⚠️  Need more samples for: {', '.join([str(g) for g in insufficient])}")
            print("     Aim for 100-200 samples per gesture for best accuracy")
        
        if not insufficient and not missing:
            print("  ✓ All gestures have sufficient samples!")
            print("  ✓ Ready to train the model!")
            print("\n  Next step: jupyter notebook keypoint_classification_EN.ipynb")
        
        # Check data format
        print(f"\nData format check:")
        sample_row = samples[0]
        expected_cols = 43  # 1 label + 42 coordinates
        actual_cols = len(sample_row)
        
        if actual_cols == expected_cols:
            print(f"  ✓ Data format correct ({actual_cols} columns)")
        else:
            print(f"  ⚠️  Expected {expected_cols} columns, found {actual_cols}")

except FileNotFoundError:
    print(f"\n❌ CSV file not found: {CSV_FILE}")
    print("   Run collect_gesture_data.py first!")
except Exception as e:
    print(f"\n❌ Error reading file: {e}")

print("\n" + "="*60)
