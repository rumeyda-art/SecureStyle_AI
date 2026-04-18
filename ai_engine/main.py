"""
SecureStyle AI - Main Test Script
Analyzes test.jpg image for clothing detection and saves results
"""

import os
import sys
from src.clothing_detector import ClothingDetector

def main():
    """Main function to analyze test image and save results"""
    
    # File paths
    input_image = "data/test.jpg"
    output_image = "data/sonuc.jpg"
    
    print("=== SecureStyle AI - Kiyafet Tespiti ===")
    print(f"Giris resmi: {input_image}")
    print(f"Cikis resmi: {output_image}")
    print()
    
    # Check if input image exists
    if not os.path.exists(input_image):
        print(f"Hata: {input_image} dosyasi bulunamadi!")
        print("Lutfen ai_engine/data klasorune test.jpg adinda bir resim ekleyin.")
        return
    
    try:
        # Initialize clothing detector
        print("Kiyafet dedektoru baslatiliyor...")
        detector = ClothingDetector()
        print("Dedektor baslatildi.")
        print()
        
        # Detect clothing items
        print("Kiyafetler tespit ediliyor...")
        detections = detector.detect_clothing(input_image)
        
        if not detections:
            print("Hic kiyafet tesbit edilemedi.")
            print("Daha dusuk confidence degeri ile denenebilir.")
        else:
            print(f"{len(detections)} adet kiyafet tespit edildi:")
            print()
            
            for i, item in enumerate(detections, 1):
                print(f"{i}. {item['label']} ({item['category']})")
                print(f"   Guven skoru: {item['confidence']:.2f}")
                print(f"   Konum: ({item['bbox']['x1']:.0f}, {item['bbox']['y1']:.0f}) - ({item['bbox']['x2']:.0f}, {item['bbox']['y2']:.0f})")
                print()
        
        # Visualize detections and save
        print("Sonuclari gorsellestirme ve kaydetme...")
        try:
            # Check if method exists
            if hasattr(detector, 'visualize_detections'):
                result_image = detector.visualize_detections(input_image, output_image, detections)
                print(f"Sonuç resmi kaydedildi: {output_image}")
            else:
                print("Hata: visualize_detections metodu bulunamadi!")
                print("Mevcut metodlar:", [method for method in dir(detector) if not method.startswith('_')])
        except Exception as e:
            print(f"Gorsellestirme hatasi: {e}")
        
        # Get wardrobe summary
        summary = detector.get_wardrobe_summary(input_image)
        print()
        print("=== Gardrop Ozeti ===")
        print(f"Toplam esya sayisi: {summary['total_items']}")
        print("Kategoriler:")
        for category, count in summary['categories'].items():
            print(f"  {category}: {count} adet")
        
        print()
        print("=== Analiz Tamamlandi ===")
        
    except Exception as e:
        print(f"Hata olustu: {e}")
        print("Lutfen tum bagimliliklarin yuklendiinden emin olun:")
        print("pip install -r requirements.txt")

if __name__ == "__main__":
    main()
