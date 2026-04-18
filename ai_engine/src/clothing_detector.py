"""
SecureStyle AI - Clothing Detection Module
Uses YOLOv8 for object detection to identify clothing items in user's closet
"""

import cv2
import numpy as np
from ultralytics import YOLO
import torch
from typing import List, Dict, Tuple
import os

class ClothingDetector:
    """
    Clothing detection class using YOLOv8 model
    Detects clothing items: tops, bottoms, shoes, accessories
    """
    
    def __init__(self, model_path: str = None):
        """
        Initialize the clothing detector
        
        Args:
            model_path: Path to custom trained YOLOv8 model
                       If None, uses trained fashion model
        """
        self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
        
        # Default path to trained fashion model
        default_model_path = "runs/detect/models/fashion/train_20260416_234553/weights/best.pt"
        
        print(f"Looking for model at: {default_model_path}")
        print(f"Model exists: {os.path.exists(default_model_path)}")
        
        if model_path and os.path.exists(model_path):
            print(f"Using custom model: {model_path}")
            self.model = YOLO(model_path)
        elif os.path.exists(default_model_path):
            print(f"SecureStyle AI: Eğitilmiş moda modeli yükleniyor: {default_model_path}")
            self.model = YOLO(default_model_path)
        else:
            # Fallback to pretrained YOLOv8n model
            print("SecureStyle AI: Varsayılan YOLOv8n modeli yükleniyor...")
            self.model = YOLO('yolov8n.pt')
        
        # Fashion model classes (from Roboflow dataset)
        self.fashion_classes = [
            'blazer', 'cardigan', 'dress', 'formal_shirt', 'hoodie', 
            'jeans', 'longsleeve', 'pullover', 'shorts', 'skirt', 
            'sweaters', 'sweatshirt', 't-shirt', 'top', 'trousers', 'vest'
        ]
        
        # Custom clothing categories for better organization
        self.clothing_categories = {
            'tops': ['blazer', 'cardigan', 'formal_shirt', 'hoodie', 'longsleeve', 'pullover', 'sweaters', 'sweatshirt', 't-shirt', 'top'],
            'bottoms': ['jeans', 'shorts', 'skirt', 'trousers'],
            'dresses': ['dress'],
            'outerwear': ['blazer', 'cardigan', 'hoodie', 'pullover', 'sweaters', 'sweatshirt'],
            'accessories': ['vest']
        }
    
    def detect_clothing(self, image_path: str) -> List[Dict]:
        """
        Detect clothing items in an image
        
        Args:
            image_path: Path to the image file
            
        Returns:
            List of detected clothing items with bounding boxes and labels
        """
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Image not found: {image_path}")
        
        # Run inference
        results = self.model(image_path, conf=0.3)
        
        detected_items = []
        
        for result in results:
            boxes = result.boxes
            if boxes is not None:
                for box in boxes:
                    # Get box coordinates
                    x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                    conf = box.conf[0].cpu().numpy()
                    cls = int(box.cls[0].cpu().numpy())
                    
                    # Get class name
                    class_name = self.model.names[cls]
                    
                    # Debug: print detected class
                    print(f"Detected class: {class_name}")
                    
                    # Filter for clothing-related items
                    if self._is_clothing_item(class_name):
                        item = {
                            'label': class_name,
                            'confidence': float(conf),
                            'bbox': {
                                'x1': float(x1),
                                'y1': float(y1),
                                'x2': float(x2),
                                'y2': float(y2)
                            },
                            'category': self._categorize_clothing(class_name)
                        }
                        detected_items.append(item)
        
        return detected_items
    
    def _is_clothing_item(self, class_name: str) -> bool:
        """
        Check if detected class is a clothing item
        
        Args:
            class_name: Name of the detected class
            
        Returns:
            True if it's a clothing item, False otherwise
        """
        # All fashion model classes are clothing items
        return class_name in self.fashion_classes
    
    def _categorize_clothing(self, class_name: str) -> str:
        """
        Categorize clothing item into main categories
        
        Args:
            class_name: Name of the clothing item
            
        Returns:
            Category name (tops, bottoms, dresses, outerwear, accessories)
        """
        class_name_lower = class_name.lower()
        
        for category, items in self.clothing_categories.items():
            if any(item in class_name_lower for item in items):
                return category
        
        return 'other'
    
    def visualize_detections(self, image_path: str, output_path: str = None, 
                           detections: List[Dict] = None) -> np.ndarray:
        """
        Visualize detected clothing items on the image
        
        Args:
            image_path: Path to the original image
            output_path: Path to save the annotated image
            detections: List of detection results (if None, will run detection)
            
        Returns:
            Annotated image as numpy array
        """
        if detections is None:
            detections = self.detect_clothing(image_path)
        
        # Load image
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"Could not load image: {image_path}")
        
        # Draw bounding boxes
        for item in detections:
            bbox = item['bbox']
            label = f"{item['label']}: {item['confidence']:.2f}"
            category = item['category']
            
            # Choose color based on category
            color = self._get_category_color(category)
            
            # Draw rectangle
            cv2.rectangle(image, 
                         (int(bbox['x1']), int(bbox['y1'])),
                         (int(bbox['x2']), int(bbox['y2'])),
                         color, 2)
            
            # Draw label
            label_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 2)[0]
            cv2.rectangle(image,
                         (int(bbox['x1']), int(bbox['y1']) - label_size[1] - 10),
                         (int(bbox['x1']) + label_size[0], int(bbox['y1'])),
                         color, -1)
            cv2.putText(image, label,
                       (int(bbox['x1']), int(bbox['y1']) - 5),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
        
        # Save if output path provided
        if output_path:
            cv2.imwrite(output_path, image)
        
        return image
    
    def _get_category_color(self, category: str) -> Tuple[int, int, int]:
        """
        Get color for each clothing category
        
        Args:
            category: Clothing category
            
        Returns:
            RGB color tuple
        """
        colors = {
            'tops': (255, 0, 0),        # Red
            'bottoms': (0, 255, 0),     # Green
            'dresses': (255, 0, 255),    # Magenta
            'outerwear': (0, 0, 255),     # Blue
            'accessories': (255, 255, 0), # Yellow
            'other': (128, 128, 128)     # Gray
        }
        return colors.get(category, (128, 128, 128))
    
    def get_wardrobe_summary(self, image_path: str) -> Dict:
        """
        Get a summary of detected clothing items
        
        Args:
            image_path: Path to the image
            
        Returns:
            Dictionary with clothing summary statistics
        """
        detections = self.detect_clothing(image_path)
        
        summary = {
            'total_items': len(detections),
            'categories': {},
            'items': []
        }
        
        for item in detections:
            category = item['category']
            
            # Count by category
            if category not in summary['categories']:
                summary['categories'][category] = 0
            summary['categories'][category] += 1
            
            # Add item details
            summary['items'].append({
                'label': item['label'],
                'category': category,
                'confidence': item['confidence']
            })
        
        return summary


def main():
    """
    Example usage of the ClothingDetector
    """
    # Initialize detector
    detector = ClothingDetector()
    
    # Example image path (should be replaced with actual image)
    image_path = "test_image.jpg"
    
    try:
        # Detect clothing items
        detections = detector.detect_clothing(image_path)
        print(f"Detected {len(detections)} clothing items:")
        
        for i, item in enumerate(detections, 1):
            print(f"{i}. {item['label']} ({item['category']}) - Confidence: {item['confidence']:.2f}")
        
        # Get wardrobe summary
        summary = detector.get_wardrobe_summary(image_path)
        print(f"\nWardrobe Summary:")
        print(f"Total items: {summary['total_items']}")
        print(f"Categories: {summary['categories']}")
        
        # Visualize detections
        output_image = detector.visualize_detections(image_path, "output_detections.jpg")
        print(f"\nAnnotated image saved as 'output_detections.jpg'")
        
    except FileNotFoundError:
        print(f"Error: Image file '{image_path}' not found.")
        print("Please provide a valid image path to test the clothing detector.")
    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    main()
from ultralytics import YOLO
import cv2

class ClothingDetector:
    def __init__(self):
        # YOLOv8'in en hafif ve hızlı modelini yüklüyoruz (nano versiyonu)
        print("SecureStyle AI: YOLO modeli başlatılıyor...")
        self.model = YOLO('yolov8n.pt') 

    def detect_clothing(self, image_path):
        print(f"Görsel analiz ediliyor: {image_path}")
        
        # Modeli görsel üzerinde çalıştır
        results = self.model(image_path)
        
        # Sonuçları görselleştir
        for r in results:
            im_array = r.plot()  # Tespit edilen nesnelerin etrafına kutu çizer
            cv2.imshow("SecureStyle AI - Tespit Sonuclari", im_array)
            cv2.waitKey(0)  # Herhangi bir tuşa basılana kadar pencereyi açık tutar
            cv2.destroyAllWindows()

if __name__ == "__main__":
    # Sınıfımızı başlatalım
    detector = ClothingDetector()
    
    # Not: Çalıştırmadan önce 'data' klasörüne bir test fotoğrafı (örneğin test.jpg) eklemelisin.
    detector.detect_clothing("../data/test.jpg") 
