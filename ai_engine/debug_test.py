"""
Debug test to see what's happening
"""

import os
from src.clothing_detector import ClothingDetector

def main():
    print("=== Debug Test ===")
    
    # Test model path
    default_model_path = "runs/detect/models/fashion/train_20260416_234553/weights/best.pt"
    print(f"Model path: {default_model_path}")
    print(f"Model exists: {os.path.exists(default_model_path)}")
    
    if os.path.exists(default_model_path):
        print("Model file exists!")
        print("File size:", os.path.getsize(default_model_path))
    else:
        print("Model file NOT found!")
    
    # Try to create detector
    try:
        detector = ClothingDetector()
        print("Detector created successfully!")
    except Exception as e:
        print(f"Error creating detector: {e}")

if __name__ == "__main__":
    main()
