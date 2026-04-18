"""
SecureStyle AI - Encryption Integration Test
Tests the integration of fashion detection with AES-256 encryption
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'security_module'))

from ultralytics import YOLO
from data_encryptor import DataEncryptor

def find_latest_model():
    """
    Find the latest trained model in runs/detect/ directory
    
    Returns:
        Path to the latest best.pt model, or None if not found
    """
    runs_dir = os.path.join(os.path.dirname(__file__), "runs/detect")
    
    if not os.path.exists(runs_dir):
        print(f"Error: Runs directory not found at {runs_dir}")
        return None
    
    # Look for fashion training directories
    fashion_dirs = []
    for item in os.listdir(runs_dir):
        item_path = os.path.join(runs_dir, item)
        if os.path.isdir(item_path):
            # Check if this is the models directory with fashion subdirectory
            if item == 'models':
                fashion_path = os.path.join(item_path, 'fashion')
                if os.path.exists(fashion_path):
                    # Add all fashion training directories
                    for fashion_item in os.listdir(fashion_path):
                        fashion_item_path = os.path.join(fashion_path, fashion_item)
                        if os.path.isdir(fashion_item_path):
                            fashion_dirs.append(fashion_item_path)
            elif 'fashion' in item.lower():
                fashion_dirs.append(item_path)
    
    if not fashion_dirs:
        print("Error: No fashion training directories found")
        return None
    
    # Sort directories by modification time, newest first
    fashion_dirs.sort(key=os.path.getmtime, reverse=True)
    
    # Try each directory in order of newest to oldest
    for fashion_dir in fashion_dirs:
        # Look for best.pt in weights subdirectory
        weights_dir = os.path.join(fashion_dir, 'weights')
        if os.path.exists(weights_dir):
            best_pt = os.path.join(weights_dir, 'best.pt')
            if os.path.exists(best_pt):
                print(f"Found latest model: {best_pt}")
                return best_pt
        
        # If weights directory doesn't exist, look for best.pt directly
        best_pt = os.path.join(fashion_dir, 'best.pt')
        if os.path.exists(best_pt):
            print(f"Found latest model: {best_pt}")
            return best_pt
    
    print("Error: No best.pt found in any fashion training directory")
    return None

def test_encryption_integration():
    """Test encryption integration with fashion detection"""
    
    print("=== SecureStyle AI - Encryption Integration Test ===")
    
    # Initialize components
    test_image = os.path.join(os.path.dirname(__file__), "data/test.jpg")
    
    # Find the latest trained model dynamically
    model_path = find_latest_model()
    
    if not model_path:
        print("Error: No trained model found")
        return False
    
    if not os.path.exists(model_path):
        print(f"Error: Model not found at {model_path}")
        return False
    
    if not os.path.exists(test_image):
        print(f"Error: Test image not found at {test_image}")
        return False
    
    try:
        # Load fashion model
        print("Loading fashion model...")
        model = YOLO(model_path)
        
        # Initialize encryptor
        print("Initializing AES-256 encryptor...")
        encryptor = DataEncryptor()
        
        # Run detection
        print(f"Running detection on {test_image}...")
        results = model(test_image, conf=0.3)
        
        # Process detection results
        detections = []
        for result in results:
            boxes = result.boxes
            if boxes is not None:
                for box in boxes:
                    x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                    conf = box.conf[0].cpu().numpy()
                    cls = int(box.cls[0].cpu().numpy())
                    class_name = model.names[cls]
                    
                    item = {
                        'label': class_name,
                        'confidence': float(conf),
                        'bbox': {
                            'x1': float(x1),
                            'y1': float(y1),
                            'x2': float(x2),
                            'y2': float(y2)
                        }
                    }
                    detections.append(item)
        
        print(f"Detected {len(detections)} clothing items:")
        for i, item in enumerate(detections, 1):
            print(f"  {i}. {item['label']} (confidence: {item['confidence']:.2f})")
        
        # Encrypt detection data
        print("\nEncrypting detection data...")
        encrypted_data = encryptor.encrypt_clothing_data(detections)
        print(f"Encrypted data length: {len(encrypted_data)} characters")
        print(f"Encrypted data preview: {encrypted_data[:100]}...")
        
        # Decrypt detection data
        print("\nDecrypting detection data...")
        decrypted_data = encryptor.decrypt_clothing_data(encrypted_data)
        print(f"Decrypted {len(decrypted_data)} items")
        
        # Verify integrity
        integrity = encryptor.verify_data_integrity(detections, encrypted_data)
        print(f"Data integrity verified: {integrity}")
        
        # Test single item encryption
        if detections:
            print("\nTesting single item encryption...")
            single_item = detections[0]
            single_encrypted = encryptor.encrypt_single_item(
                single_item['label'], 
                single_item['confidence'], 
                single_item['bbox']
            )
            single_decrypted = encryptor.decrypt_single_item(single_encrypted)
            print(f"Single item test: {single_decrypted}")
        
        # Generate secure key for production
        print("\nGenerating secure key for production...")
        secure_key = encryptor.generate_secure_key()
        print(f"Secure key generated: {secure_key}")
        
        print("\n=== Encryption Integration Test Successful! ===")
        print("Fashion detection data is now securely encrypted with AES-256!")
        
        return True
        
    except Exception as e:
        print(f"Test failed: {e}")
        return False

if __name__ == "__main__":
    success = test_encryption_integration()
    if success:
        print("\nIntegration test completed successfully!")
        print("The SecureStyle AI system now provides:")
        print("1. Fashion detection with custom trained model")
        print("2. AES-256 encryption for user privacy")
        print("3. Data integrity verification")
        print("4. Secure key generation")
    else:
        print("\nIntegration test failed. Please check the error messages above.")
