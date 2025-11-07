#!/bin/bash
# Quick Setup Script for Gesture Control System
# Run this after cloning/setting up the project

echo "=========================================="
echo "Gesture Control System - Quick Setup"
echo "=========================================="
echo ""

# Check Python installation
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 not found. Please install Python 3.8 or higher."
    exit 1
fi

echo "✓ Python3 found: $(python3 --version)"
echo ""

# Install dependencies
echo "📦 Installing Python dependencies..."
pip3 install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✓ Dependencies installed successfully"
else
    echo "❌ Error installing dependencies"
    exit 1
fi

echo ""
echo "=========================================="
echo "Setup Complete! Next Steps:"
echo "=========================================="
echo ""
echo "1️⃣  Collect Training Data:"
echo "   python3 collect_gesture_data.py"
echo ""
echo "2️⃣  Train the Model:"
echo "   jupyter notebook keypoint_classification_EN.ipynb"
echo "   (Run all cells in the notebook)"
echo ""
echo "3️⃣  Upload ESP32 Code:"
echo "   - Open ESP32_RoboticArm.ino in Arduino IDE"
echo "   - Update WiFi credentials"
echo "   - Upload to ESP32"
echo "   - Note the IP address from Serial Monitor"
echo ""
echo "4️⃣  Update ESP32 IP in Python:"
echo "   - Edit gesture_control.py"
echo "   - Set ESP32_IP to your ESP32's IP address"
echo ""
echo "5️⃣  Run Gesture Control:"
echo "   python3 gesture_control.py"
echo ""
echo "=========================================="
echo "For detailed instructions, see README.md"
echo "=========================================="
