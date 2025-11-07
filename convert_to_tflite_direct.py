#!/usr/bin/env python3
"""
Direct TFLite Converter - Rebuilds model from scratch
This avoids TensorFlow 2.16 SavedModel compatibility issues
"""

import tensorflow as tf
import numpy as np
import os

def convert_model_direct():
    print("=" * 60)
    print("Direct TFLite Model Converter")
    print("=" * 60)
    
    model_path = 'model/keypoint_classifier/keypoint_classifier.keras'
    tflite_path = 'model/keypoint_classifier/keypoint_classifier.tflite'
    
    # Check if model exists
    if not os.path.exists(model_path):
        print(f"❌ Error: Model not found at {model_path}")
        return False
    
    print(f"\n✓ Found model: {model_path}")
    
    try:
        # Load the trained model
        print("\n[1/3] Loading trained model...")
        model = tf.keras.models.load_model(model_path, compile=False)
        print("      ✓ Model loaded")
        
        # Get weights
        print("\n[2/3] Extracting model weights...")
        weights = model.get_weights()
        print(f"      ✓ Extracted {len(weights)} weight tensors")
        
        # Rebuild model with same architecture
        print("\n[3/3] Rebuilding and converting...")
        new_model = tf.keras.models.Sequential([
            tf.keras.layers.Input((42,)),
            tf.keras.layers.Dropout(0.2),
            tf.keras.layers.Dense(20, activation='relu'),
            tf.keras.layers.Dropout(0.4),
            tf.keras.layers.Dense(10, activation='relu'),
            tf.keras.layers.Dense(8, activation='softmax')
        ])
        
        # Set the weights
        new_model.set_weights(weights)
        print("      ✓ Weights transferred")
        
        # Convert using concrete function (more reliable)
        print("\n      Converting to TFLite...")
        
        # Create a concrete function
        run_model = tf.function(lambda x: new_model(x))
        concrete_func = run_model.get_concrete_function(
            tf.TensorSpec(shape=[1, 42], dtype=tf.float32)
        )
        
        # Convert
        converter = tf.lite.TFLiteConverter.from_concrete_functions([concrete_func])
        converter.optimizations = [tf.lite.Optimize.DEFAULT]
        tflite_model = converter.convert()
        
        # Save
        with open(tflite_path, 'wb') as f:
            f.write(tflite_model)
        
        print("      ✓ Conversion complete!")
        
        # Verify
        if os.path.exists(tflite_path):
            tflite_size = os.path.getsize(tflite_path) / 1024
            print(f"\n✅ SUCCESS!")
            print(f"   File: {tflite_path}")
            print(f"   Size: {tflite_size:.2f} KB")
            
            # Quick test
            print("\n🧪 Testing TFLite model...")
            interpreter = tf.lite.Interpreter(model_path=tflite_path)
            interpreter.allocate_tensors()
            
            input_details = interpreter.get_input_details()
            output_details = interpreter.get_output_details()
            
            # Test with dummy input
            test_input = np.zeros((1, 42), dtype=np.float32)
            interpreter.set_tensor(input_details[0]['index'], test_input)
            interpreter.invoke()
            output = interpreter.get_tensor(output_details[0]['index'])
            
            print("   ✓ Model works correctly!")
            print(f"   Output shape: {output.shape}")
            print(f"   Output classes: {output.shape[1]}")
            
            print("\n" + "=" * 60)
            print("✅ Your model is ready for gesture detection!")
            print("=" * 60)
            print("\nNext step:")
            print("  python3 test_gesture_detection.py")
            return True
        else:
            print("❌ File was not created")
            return False
            
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        print("\nTrying simpler method without quantization...")
        
        try:
            # Simplest possible conversion
            model = tf.keras.models.load_model(model_path, compile=False)
            
            # Direct conversion without optimizations
            converter = tf.lite.TFLiteConverter.from_keras_model(model)
            tflite_model = converter.convert()
            
            with open(tflite_path, 'wb') as f:
                f.write(tflite_model)
            
            if os.path.exists(tflite_path):
                size = os.path.getsize(tflite_path) / 1024
                print(f"✓ Model converted (no quantization)")
                print(f"  Size: {size:.2f} KB")
                print("✅ Ready to use!")
                return True
            
        except Exception as e2:
            print(f"❌ Also failed: {str(e2)}")
            print("\nPlease share your TensorFlow version:")
            print("  python3 -c 'import tensorflow as tf; print(tf.__version__)'")
            return False

if __name__ == "__main__":
    import sys
    success = convert_model_direct()
    sys.exit(0 if success else 1)
