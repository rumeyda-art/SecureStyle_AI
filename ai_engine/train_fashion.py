"""
SecureStyle AI - Fashion Model Training Script
Trains YOLOv8 model specifically for fashion item detection
"""

import os
import sys
import yaml
import torch
from ultralytics import YOLO
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
from typing import Dict, List, Tuple
import shutil
from datetime import datetime

class FashionTrainer:
    """
    Fashion model trainer for YOLOv8
    Handles training, validation, and model management
    """
    
    def __init__(self, config_path: str = "../Clothing-Detection-5/data.yaml"):
        """
        Initialize fashion trainer
        
        Args:
            config_path: Path to the YAML configuration file
        """
        self.config_path = config_path
        self.config = self.load_config()
        self.model = None
        self.results = None
        
        # Create necessary directories
        self.create_directories()
        
        print("=== SecureStyle AI - Fashion Model Trainer ===")
        print(f"Config file: {config_path}")
        names = self.config.get('names', [])
        if isinstance(names, dict):
            print(f"Classes: {len(names)}")
            print(f"Class names: {list(names.values())}")
        else:
            print(f"Classes: {len(names)}")
            print(f"Class names: {names}")
    
    def load_config(self) -> Dict:
        """Load YAML configuration file"""
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
            return config
        except FileNotFoundError:
            print(f"Config file not found: {self.config_path}")
            print("Please create the YAML configuration file first.")
            return self.get_default_config()
        except yaml.YAMLError as e:
            print(f"Error parsing YAML file: {e}")
            return self.get_default_config()
    
    def get_default_config(self) -> Dict:
        """Get default configuration for fashion dataset"""
        return {
            'path': '../Clothing-Detection-5',
            'train': '../train/images',
            'val': '../valid/images',
            'test': '../test/images',
            'nc': 16,  # number of classes
            'names': [
                'blazer',
                'cardigan', 
                'dress',
                'formal_shirt',
                'hoodie',
                'jeans',
                'longsleeve',
                'pullover',
                'shorts',
                'skirt',
                'sweaters',
                'sweatshirt',
                't-shirt',
                'top',
                'trousers',
                'vest'
            ]
        }
    
    def create_directories(self):
        """Create necessary directory structure"""
        directories = [
            'datasets/fashion/train/images',
            'datasets/fashion/train/labels',
            'datasets/fashion/val/images',
            'datasets/fashion/val/labels',
            'datasets/fashion/test/images',
            'datasets/fashion/test/labels',
            'models/fashion',
            'logs/fashion',
            'results/fashion'
        ]
        
        for directory in directories:
            os.makedirs(directory, exist_ok=True)
    
    def prepare_model(self, model_size: str = 'n', pretrained: bool = True):
        """
        Prepare YOLOv8 model for training
        
        Args:
            model_size: Model size (n, s, m, l, x)
            pretrained: Whether to use pretrained weights
        """
        model_name = f'yolov8{model_size}.pt'
        
        if pretrained:
            print(f"Loading pretrained model: {model_name}")
            self.model = YOLO(model_name)
        else:
            print(f"Creating new model: {model_name}")
            self.model = YOLO(model_name)
        
        # Display model info
        print(f"Model parameters: {sum(p.numel() for p in self.model.model.parameters()):,}")
        print(f"Model device: {self.model.device}")
    
    def validate_dataset(self) -> bool:
        """
        Validate dataset structure and files
        
        Returns:
            True if dataset is valid, False otherwise
        """
        print("Validating dataset structure...")
        
        # Handle Roboflow dataset structure
        base_path = os.path.dirname(self.config_path)
        
        # Roboflow uses relative paths from the dataset directory
        required_paths = [
            os.path.join(base_path, self.config['train'].lstrip('../')),
            os.path.join(base_path, self.config['val'].lstrip('../')),
            os.path.join(base_path, self.config['train'].lstrip('../').replace('images', 'labels')),
            os.path.join(base_path, self.config['val'].lstrip('../').replace('images', 'labels'))
        ]
        
        for path in required_paths:
            if not os.path.exists(path):
                print(f"Missing directory: {path}")
                return False
        
        # Check for image-label pairs
        train_images = Path(os.path.join(base_path, self.config['train'].lstrip('../'))).glob('*.jpg')
        train_labels = Path(os.path.join(base_path, self.config['train'].lstrip('../').replace('images', 'labels'))).glob('*.txt')
        
        print(f"Training images: {len(list(train_images))}")
        print(f"Training labels: {len(list(train_labels))}")
        
        val_images = Path(os.path.join(base_path, self.config['val'].lstrip('../'))).glob('*.jpg')
        val_labels = Path(os.path.join(base_path, self.config['val'].lstrip('../').replace('images', 'labels'))).glob('*.txt')
        
        print(f"Validation images: {len(list(val_images))}")
        print(f"Validation labels: {len(list(val_labels))}")
        
        return True
    
    def find_latest_checkpoint(self) -> str:
        """Find the latest checkpoint file"""
        # Look in runs directory for YOLO training runs
        runs_dir = 'runs'
        if not os.path.exists(runs_dir):
            return None
        
        # Find all train directories
        train_dirs = [d for d in os.listdir(runs_dir) if d.startswith('train')]
        if not train_dirs:
            return None
        
        # Get the latest train directory
        latest_train_dir = max(train_dirs, key=lambda x: os.path.getctime(os.path.join(runs_dir, x)))
        train_path = os.path.join(runs_dir, latest_train_dir)
        
        # Look for last.pt in the latest train directory
        last_pt = os.path.join(train_path, 'weights', 'last.pt')
        if os.path.exists(last_pt):
            return last_pt
        
        # Also check for any .pt files in the train directory
        checkpoints = [f for f in os.listdir(train_path) if f.endswith('.pt')]
        if checkpoints:
            latest_checkpoint = max(checkpoints, key=lambda x: os.path.getctime(os.path.join(train_path, x)))
            return os.path.join(train_path, latest_checkpoint)
        
        return None
    
    def train_model(self, epochs: int = 100, batch_size: int = 16, 
                   img_size: int = 640, device: str = 'auto', resume: bool = False):
        """
        Train fashion detection model
        
        Args:
            epochs: Number of training epochs
            batch_size: Batch size for training
            img_size: Image size for training
            device: Device to use for training (auto, cpu, cuda)
            resume: Whether to resume from last checkpoint
        """
        if not self.model:
            print("Model not prepared. Call prepare_model() first.")
            return
        
        if not self.validate_dataset():
            print("Dataset validation failed. Please check your dataset structure.")
            return
        
        # Find latest checkpoint if resume is True
        resume_path = None
        if resume:
            resume_path = self.find_latest_checkpoint()
            if resume_path:
                print(f"Resuming from checkpoint: {resume_path}")
                # Load the checkpoint model
                self.model = YOLO(resume_path)
            else:
                print("No checkpoint found. Starting training from scratch.")
                resume = False
        
        print(f"Starting training with {epochs} epochs...")
        print(f"Batch size: {batch_size}, Image size: {img_size}")
        print(f"Device: {device}")
        print(f"Resume: {resume}")
        
        # Training parameters
        training_params = {
            'data': self.config_path,
            'epochs': epochs,
            'batch': batch_size,
            'imgsz': img_size,
            'device': device,
            'project': 'models/fashion',
            'name': f'train_{datetime.now().strftime("%Y%m%d_%H%M%S")}',
            'save': True,
            'save_period': 10,  # Save every 10 epochs
            'plots': True,
            'verbose': True,
            'patience': 20,  # Early stopping
            'lr0': 0.01,    # Initial learning rate
            'lrf': 0.01,    # Final learning rate
            'momentum': 0.937,
            'weight_decay': 0.0005,
            'warmup_epochs': 3,
            'warmup_momentum': 0.8,
            'warmup_bias_lr': 0.1,
            'box': 7.5,      # Box loss weight
            'cls': 0.5,     # Classification loss weight
            'dfl': 1.0,     # Distribution focal loss weight
            'pose': 12.0,   # Pose loss weight
            'kobj': 1.0,    # Keypoint object loss weight
            'label_smoothing': 0.0,
            'nbs': 64,      # Nominal batch size
            'hsv_h': 0.015, # HSV hue augmentation
            'hsv_s': 0.7,   # HSV saturation augmentation
            'hsv_v': 0.4,   # HSV value augmentation
            'degrees': 0.0, # Rotation augmentation
            'translate': 0.1, # Translation augmentation
            'scale': 0.5,   # Scale augmentation
            'shear': 0.0,   # Shear augmentation
            'perspective': 0.0, # Perspective augmentation
            'flipud': 0.0,  # Vertical flip augmentation
            'fliplr': 0.5,  # Horizontal flip augmentation
            'mosaic': 1.0,  # Mosaic augmentation
            'mixup': 0.0,   # Mixup augmentation
            'copy_paste': 0.0, # Copy-paste augmentation
            'resume': resume_path  # Resume from checkpoint path
        }
        
        # Start training
        try:
            self.results = self.model.train(**training_params)
            print("Training completed successfully!")
            
            # Save training results
            self.save_training_info(training_params)
            
        except Exception as e:
            print(f"Training failed: {e}")
            return
        
        return self.results
    
    def save_training_info(self, params: Dict):
        """Save training information and results"""
        info_file = f"results/fashion/training_info_{datetime.now().strftime('%Y%m%d_%H%M%S')}.yaml"
        
        training_info = {
            'timestamp': datetime.now().isoformat(),
            'parameters': params,
            'config': self.config,
            'model_info': {
                'parameters': sum(p.numel() for p in self.model.model.parameters()),
                'device': str(self.model.device),
                'model_file': self.results.save_dir if self.results else None
            }
        }
        
        with open(info_file, 'w', encoding='utf-8') as f:
            yaml.dump(training_info, f, default_flow_style=False)
        
        print(f"Training info saved: {info_file}")
    
    def evaluate_model(self, model_path: str = None):
        """
        Evaluate trained model on validation set
        
        Args:
            model_path: Path to trained model weights
        """
        if model_path:
            model = YOLO(model_path)
        elif self.results:
            # Get the best model from results
            best_model_path = os.path.join(self.results.save_dir, 'weights', 'best.pt')
            if os.path.exists(best_model_path):
                model = YOLO(best_model_path)
            else:
                print("No best model found for evaluation.")
                return
        else:
            print("No trained model available for evaluation.")
            return
        
        print("Evaluating model on validation set...")
        
        try:
            metrics = model.val(data=self.config_path, split='val')
            
            print(f"mAP50: {metrics.box.map50:.4f}")
            print(f"mAP50-95: {metrics.box.map:.4f}")
            print(f"Precision: {metrics.box.mp:.4f}")
            print(f"Recall: {metrics.box.mr:.4f}")
            
            # Save evaluation results
            eval_file = f"results/fashion/evaluation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.yaml"
            
            eval_results = {
                'timestamp': datetime.now().isoformat(),
                'map50': float(metrics.box.map50),
                'map50_95': float(metrics.box.map),
                'precision': float(metrics.box.mp),
                'recall': float(metrics.box.mr),
                'model_path': model_path or best_model_path
            }
            
            with open(eval_file, 'w', encoding='utf-8') as f:
                yaml.dump(eval_results, f, default_flow_style=False)
            
            print(f"Evaluation results saved: {eval_file}")
            
        except Exception as e:
            print(f"Evaluation failed: {e}")
    
    def test_model(self, model_path: str, test_images: List[str]):
        """
        Test model on sample images
        
        Args:
            model_path: Path to trained model
            test_images: List of test image paths
        """
        model = YOLO(model_path)
        
        print(f"Testing model on {len(test_images)} images...")
        
        for image_path in test_images:
            if os.path.exists(image_path):
                results = model(image_path)
                
                # Save results
                output_dir = f"results/fashion/test_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                os.makedirs(output_dir, exist_ok=True)
                
                for i, result in enumerate(results):
                    result.save(f"{output_dir}/result_{i}.jpg")
                
                print(f"Processed: {image_path} -> {output_dir}")
            else:
                print(f"Image not found: {image_path}")
    
    def export_model(self, model_path: str, format: str = 'onnx'):
        """
        Export trained model to different formats
        
        Args:
            model_path: Path to trained model
            format: Export format (onnx, torchscript, coreml, etc.)
        """
        model = YOLO(model_path)
        
        print(f"Exporting model to {format} format...")
        
        try:
            exported_path = model.export(format=format, imgsz=640)
            print(f"Model exported: {exported_path}")
        except Exception as e:
            print(f"Export failed: {e}")


def main():
    """Main function for fashion model training"""
    
    # Initialize trainer
    trainer = FashionTrainer()
    
    # Create sample configuration if it doesn't exist
    if not os.path.exists(trainer.config_path):
        print("Creating sample configuration file...")
        trainer.create_sample_config()
    
    # Prepare model
    trainer.prepare_model(model_size='n', pretrained=True)
    
    # Train model
    trainer.train_model(
        epochs=100,
        batch_size=16,
        img_size=640,
        device='auto'
    )
    
    # Evaluate model
    if trainer.results:
        trainer.evaluate_model()
    
    print("Fashion model training completed!")


if __name__ == "__main__":
    main()
