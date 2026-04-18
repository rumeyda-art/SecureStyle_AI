"""
SecureStyle AI - Quick Training Script
Runs training with Roboflow dataset
"""

import os
import sys
from train_fashion import FashionTrainer

def main():
    """Run training with Roboflow dataset"""
    
    print("=== SecureStyle AI - Fashion Model Training ===")
    print("Using Roboflow Clothing-Detection-5 dataset")
    print()
    
    # Check if dataset exists
    dataset_path = "../Clothing-Detection-5/data.yaml"
    if not os.path.exists(dataset_path):
        print(f"Hata: Veri seti bulunamadi: {dataset_path}")
        print("Lutfen Roboflow'dan indirdiginiz veri setini kontrol edin.")
        return
    
    # Initialize trainer
    trainer = FashionTrainer(config_path=dataset_path)
    
    print(f"Veri seti yuklendi:")
    print(f"  Sinif sayisi: {trainer.config.get('nc', 'Bilinmiyor')}")
    print(f"  Siniflar: {trainer.config.get('names', 'Bilinmiyor')}")
    print()
    
    # Validate dataset
    if not trainer.validate_dataset():
        print("Veri seti dogrulamasi basarisiz!")
        print("Lutfen veri seti yapisini kontrol edin.")
        return
    
    print("Veri seti dogrulandi!")
    print()
    
    # Prepare model
    print("Model hazirlaniyor...")
    trainer.prepare_model(model_size='n', pretrained=True)
    print()
    
    # Start training
    print("Egitim baslatiliyor...")
    print("Not: Egitim GPU varsa daha hizli olacaktir.")
    print("CPU'da egitim daha uzun surabilir.")
    print()
    
    # Training parameters
    epochs = 50  # Toplam epoch sayisi
    batch_size = 8  # CPU icin daha kucuk batch size
    resume = True  # Onceki egitimden devam et
    
    print(f"Egitim parametreleri:")
    print(f"  Epochs: {epochs}")
    print(f"  Batch size: {batch_size}")
    print(f"  Image size: 640")
    print(f"  Resume: {resume}")
    print()
    
    # Start training
    results = trainer.train_model(
        epochs=epochs,
        batch_size=batch_size,
        img_size=640,
        device='cpu',  # CPU modunda calistir
        resume=resume  # Onceki egitimden devam et
    )
    
    if results:
        print("\nEgitim tamamlandi!")
        print(f"Model kaydedildi: {results.save_dir}")
        
        # Evaluate model
        print("\nModel degerlendiriliyor...")
        trainer.evaluate_model()
        
        print("\n=== Egitim Basariyla Tamamlandi! ===")
        print("Egitilmis model artik kullanima hazir.")
        print("Model results klasorunde kaydedildi.")
        
    else:
        print("\nEgitim basarisiz oldu!")
        print("Lutfen hata mesajlarini kontrol edin.")

if __name__ == "__main__":
    main()
