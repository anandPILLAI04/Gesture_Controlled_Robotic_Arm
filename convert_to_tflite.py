#!/usr/bin/env python3
"""
Standalone TFLite Converter
Use this if the notebook keeps crashing during TFLite conversion
"""

import tensorflow as tf
import os
import sys

def convert_model():
    # Paths
    model_path = 'model/keypoint_classifier/keypoint_classifier.keras'
    tflite_path = 'model/keypoint_classifier/keypoint_classifier.tflite'
    
    print("=" * 60)
    print("TensorFlow Lite Model Converter")
    print("=" * 60)
    
    # Check if model exists
    if not os.path.exists(model_path):
        print(f"❌ Error: Model not found at {model_path}")
        print("   Please train the model first using the Jupyter notebook!")
        return False
    
    print(f"\n✓ Found model: {model_path}")
    file_size = os.path.getsize(model_path) / 1024
    print(f"  Size: {file_size:.2f} KB")
    
    try:
        # Load the Keras model
        print("\n[1/5] Loading Keras model...")
        model = tf.keras.models.load_model(model_path)
        print("      ✓ Model loaded successfully")
        print(f"      Input shape: {model.input_shape}")
        print(f"      Output shape: {model.output_shape}")
        
        # Save in SavedModel format first (more compatible)
        print("\n[2/5] Converting to SavedModel format...")
        saved_model_dir = 'model/keypoint_classifier/saved_model_temp'
        tf.saved_model.save(model, saved_model_dir)
        print(f"      ✓ Saved to: {saved_model_dir}")
        
        # Create converter from SavedModel
        print("\n[3/5] Creating TFLite converter...")
        converter = tf.lite.TFLiteConverter.from_saved_model(saved_model_dir)
        print("      ✓ Converter created")
        
        # Apply optimizations
        print("\n[4/5] Applying optimizations...")
        converter.optimizations = [tf.lite.Optimize.DEFAULT]
        print("      ✓ Quantization enabled")
        
        # Convert
        print("\n[5/5] Converting to TFLite format...")
        print("      (This may take 30-60 seconds...)")
        tflite_model = converter.convert()
        print("      ✓ Conversion complete!")
        
        # Clean up temporary SavedModel
        import shutil
        if os.path.exists(saved_model_dir):
            shutil.rmtree(saved_model_dir)
            print("      ✓ Cleaned up temporary files")
        
        # Save
        print(f"\n📝 Saving to: {tflite_path}")
        with open(tflite_path, 'wb') as f:
            f.write(tflite_model)
        
        # Verify
        if os.path.exists(tflite_path):
            tflite_size = os.path.getsize(tflite_path) / 1024
            print(f"✓ TFLite model saved successfully!")
            print(f"  Size: {tflite_size:.2f} KB")
            print(f"  Compression: {(1 - tflite_size/file_size)*100:.1f}% smaller")
            
            # Quick test
            print("\n🧪 Testing TFLite model...")
            interpreter = tf.lite.Interpreter(model_path=tflite_path)
            interpreter.allocate_tensors()
            print("   ✓ Model loads correctly!")
            
            input_details = interpreter.get_input_details()
            output_details = interpreter.get_output_details()
            print(f"   Input shape: {input_details[0]['shape']}")
            print(f"   Output shape: {output_details[0]['shape']}")
            
            print("\n" + "=" * 60)
            print("✅ SUCCESS! Your model is ready to use!")
            print("=" * 60)
            print("\nNext step: Test with gesture detection")
            print("  python3 test_gesture_detection.py")
            return True
        else:
            print("❌ Error: File was not created")
            return False
            
    except Exception as e:
        print(f"\n❌ Error during conversion: {str(e)}")
        print("\n🔄 Trying alternative method (without quantization)...")
        
        try:
            # Reload model and try SavedModel path without quantization
            model = tf.keras.models.load_model(model_path)
            saved_model_dir = 'model/keypoint_classifier/saved_model_temp'
            tf.saved_model.save(model, saved_model_dir)
            
            converter = tf.lite.TFLiteConverter.from_saved_model(saved_model_dir)
            # No optimizations - more stable
            tflite_model = converter.convert()
            
            with open(tflite_path, 'wb') as f:
                f.write(tflite_model)
            
            # Clean up
            import shutil
            if os.path.exists(saved_model_dir):
                shutil.rmtree(saved_model_dir)
            
            print("✓ Model converted without quantization")
            print("  (Slightly larger file, but still works perfectly!)")
            
            # Verify
            if os.path.exists(tflite_path):
                tflite_size = os.path.getsize(tflite_path) / 1024
                print(f"  Size: {tflite_size:.2f} KB")
                print("\n✅ SUCCESS!")
            return True
            
        except Exception as e2:
            print(f"❌ Alternative method also failed: {str(e2)}")
            print("\n⚠️  Please check:")
            print("   1. TensorFlow version: pip show tensorflow")
            print("   2. Model file integrity")
            print("   3. Available memory")
            return False

if __name__ == "__main__":
    success = convert_model()
    sys.exit(0 if success else 1)
