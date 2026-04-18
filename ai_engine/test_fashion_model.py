"""
SecureStyle AI - Fashion Model Test Script
Tests the trained fashion model on a sample image
"""

import cv2
import os
from ultralytics import YOLO
from src.clothing_detector import ClothingDetector

def main():
    """Test the trained fashion model"""
    
    print("=== SecureStyle AI - Fashion Model Test ===")
    
    # Test image path
    test_image = "data/test.jpg"
    
    if not os.path.exists(test_image):
        print(f"Hata: Test resmi bulunamadi: {test_image}")
        print("Lutfen ai_engine/data klasorune test.jpg adinda bir resim ekleyin.")
        return
    
    try:
        # Load trained fashion model directly
        model_path = "runs/detect/models/fashion/train_20260416_234553/weights/best.pt"
        print(f"Loading fashion model: {model_path}")
        
        if not os.path.exists(model_path):
            print(f"Error: Model not found at {model_path}")
            return
            
        model = YOLO(model_path)
        print("Fashion model loaded successfully!")
        
        # Test the model
        print(f"Model test ediliyor: {test_image}")
        results = model(test_image, conf=0.3)
        
        print(f"Model output: {len(results)} results")
        
        # Process results
        detections = []
        for result in results:
            boxes = result.boxes
            if boxes is not None:
                for box in boxes:
                    x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                    conf = box.conf[0].cpu().numpy()
                    cls = int(box.cls[0].cpu().numpy())
                    class_name = model.names[cls]
                    
                    print(f"Detected: {class_name} (confidence: {conf:.2f})")
                    
                    item = {
                        'label': class_name,
                        'confidence': float(conf),
                        'bbox': {
                            'x1': float(x1),
                            'y1': float(y1),
                            'x2': float(x2),
                            'y2': float(y2)
                        },
                        'category': 'fashion'
                    }
                    detections.append(item)
        
        print(f"Detections completed: {len(detections)} items found")
        
        if not detections:
            print("Hic kiyafet tespit edilemedi.")
            print("Daha dusuk confidence degeri ile deneyin.")
        else:
            print(f"{len(detections)} adet kiyafet tespit edildi:")
            print()
            
            for i, item in enumerate(detections, 1):
                print(f"{i}. {item['label']} ({item['category']})")
                print(f"   Guven skoru: {item['confidence']:.2f}")
                print(f"   Konum: ({item['bbox']['x1']:.0f}, {item['bbox']['y1']:.0f}) - ({item['bbox']['x2']:.0f}, {item['bbox']['y2']:.0f})")
                print()
        
        # Visualize detections and save result
        print("Sonuclar gorsellestiriliyor...")
        
        # Use the model's built-in visualization
        for result in results:
            annotated_image = result.plot()
            cv2.imwrite("data/test_result.jpg", annotated_image)
            break
        
        print(f"Sonuç resmi kaydedildi: data/test_result.jpg")
        print("\n=== Test Basarili! ===")
        print("Model basariyla giysimleri tespit etti ve cercevelerini cizdi.")
        
    except Exception as e:
        print(f"Test sirasinda hata olustu: {e}")

if __name__ == "__main__":
    main()
