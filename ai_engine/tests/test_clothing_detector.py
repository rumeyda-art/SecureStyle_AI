"""
SecureStyle AI - Clothing Detection Module Tests
Test suite for YOLOv8 clothing detection functionality
"""

import unittest
import numpy as np
import cv2
import os
import tempfile
from unittest.mock import patch, MagicMock
import sys

# Add the src directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from clothing_detector import ClothingDetector


class TestClothingDetector(unittest.TestCase):
    """Test cases for ClothingDetector class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.detector = ClothingDetector()
        self.temp_dir = tempfile.mkdtemp()
        
        # Create a dummy test image
        self.test_image_path = os.path.join(self.temp_dir, 'test_image.jpg')
        dummy_image = np.zeros((480, 640, 3), dtype=np.uint8)
        cv2.imwrite(self.test_image_path, dummy_image)
    
    def tearDown(self):
        """Clean up test fixtures"""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_detector_initialization(self):
        """Test detector initialization"""
        # Test with default model
        detector = ClothingDetector()
        self.assertIsNotNone(detector.model)
        self.assertEqual(detector.device, 'cuda' if detector.model.device.type == 'cuda' else 'cpu')
        
        # Test with custom model path (non-existent)
        detector = ClothingDetector('non_existent_model.pt')
        self.assertIsNotNone(detector.model)  # Should fall back to default
    
    def test_is_clothing_item(self):
        """Test clothing item identification"""
        # Test positive cases
        self.assertTrue(self.detector._is_clothing_item('shirt'))
        self.assertTrue(self.detector._is_clothing_item('T-SHIRT'))
        self.assertTrue(self.detector._is_clothing_item('person'))  # Should be filtered out
        
        # Test negative cases
        self.assertFalse(self.detector._is_clothing_item('car'))
        self.assertFalse(self.detector._is_clothing_item('bottle'))
        self.assertFalse(self.detector._is_clothing_item('laptop'))
    
    def test_categorize_clothing(self):
        """Test clothing categorization"""
        # Test tops
        self.assertEqual(self.detector._categorize_clothing('shirt'), 'tops')
        self.assertEqual(self.detector._categorize_clothing('jacket'), 'tops')
        
        # Test bottoms
        self.assertEqual(self.detector._categorize_clothing('pants'), 'bottoms')
        self.assertEqual(self.detector._categorize_clothing('jeans'), 'bottoms')
        
        # Test shoes
        self.assertEqual(self.detector._categorize_clothing('shoes'), 'shoes')
        self.assertEqual(self.detector._categorize_clothing('boots'), 'shoes')
        
        # Test accessories
        self.assertEqual(self.detector._categorize_clothing('hat'), 'accessories')
        self.assertEqual(self.detector._categorize_clothing('tie'), 'accessories')
        
        # Test unknown
        self.assertEqual(self.detector._categorize_clothing('unknown_item'), 'other')
    
    def test_get_category_color(self):
        """Test category color mapping"""
        colors = self.detector._get_category_color('tops')
        self.assertEqual(len(colors), 3)
        self.assertIsInstance(colors, tuple)
        
        # Test all categories
        categories = ['tops', 'bottoms', 'shoes', 'accessories', 'other']
        for category in categories:
            color = self.detector._get_category_color(category)
            self.assertEqual(len(color), 3)
            self.assertTrue(all(0 <= c <= 255 for c in color))
    
    @patch('clothing_detector.YOLO')
    def test_detect_clothing_file_not_found(self, mock_yolo):
        """Test detection with non-existent file"""
        mock_model = MagicMock()
        mock_yolo.return_value = mock_model
        
        detector = ClothingDetector()
        
        with self.assertRaises(FileNotFoundError):
            detector.detect_clothing('non_existent_image.jpg')
    
    @patch('clothing_detector.YOLO')
    def test_detect_clothing_with_mock_results(self, mock_yolo):
        """Test detection with mocked YOLO results"""
        # Mock YOLO model and results
        mock_model = MagicMock()
        mock_yolo.return_value = mock_model
        
        # Create mock detection results
        mock_box = MagicMock()
        mock_box.xyxy = [np.array([100, 100, 200, 200])]
        mock_box.conf = [np.array([0.85])]
        mock_box.cls = [np.array([0])]  # person class
        
        mock_result = MagicMock()
        mock_result.boxes = [mock_box]
        mock_model.return_value = [mock_result]
        mock_model.names = {0: 'person'}
        
        detector = ClothingDetector()
        
        # Test detection (should return empty since 'person' is not clothing)
        detections = detector.detect_clothing(self.test_image_path)
        self.assertEqual(len(detections), 0)
    
    def test_get_wardrobe_summary_empty(self):
        """Test wardrobe summary with no detections"""
        with patch.object(self.detector, 'detect_clothing', return_value=[]):
            summary = self.detector.get_wardrobe_summary(self.test_image_path)
            
            self.assertEqual(summary['total_items'], 0)
            self.assertEqual(summary['categories'], {})
            self.assertEqual(summary['items'], [])
    
    def test_get_wardrobe_summary_with_items(self):
        """Test wardrobe summary with detected items"""
        mock_detections = [
            {
                'label': 'shirt',
                'confidence': 0.85,
                'bbox': {'x1': 100, 'y1': 100, 'x2': 200, 'y2': 200},
                'category': 'tops'
            },
            {
                'label': 'pants',
                'confidence': 0.90,
                'bbox': {'x1': 150, 'y1': 250, 'x2': 250, 'y2': 350},
                'category': 'bottoms'
            },
            {
                'label': 'shirt',
                'confidence': 0.80,
                'bbox': {'x1': 300, 'y1': 100, 'x2': 400, 'y2': 200},
                'category': 'tops'
            }
        ]
        
        with patch.object(self.detector, 'detect_clothing', return_value=mock_detections):
            summary = self.detector.get_wardrobe_summary(self.test_image_path)
            
            self.assertEqual(summary['total_items'], 3)
            self.assertEqual(summary['categories']['tops'], 2)
            self.assertEqual(summary['categories']['bottoms'], 1)
            self.assertEqual(len(summary['items']), 3)
    
    def test_visualize_detections_with_mock_detections(self):
        """Test visualization with mocked detections"""
        mock_detections = [
            {
                'label': 'shirt',
                'confidence': 0.85,
                'bbox': {'x1': 100, 'y1': 100, 'x2': 200, 'y2': 200},
                'category': 'tops'
            }
        ]
        
        # Test visualization
        result_image = self.detector.visualize_detections(
            self.test_image_path, 
            detections=mock_detections
        )
        
        self.assertIsNotNone(result_image)
        self.assertEqual(result_image.shape, (480, 640, 3))  # Should match original image
    
    def test_visualize_detections_without_output_path(self):
        """Test visualization without saving output"""
        with patch.object(self.detector, 'detect_clothing', return_value=[]):
            result_image = self.detector.visualize_detections(self.test_image_path)
            self.assertIsNotNone(result_image)
    
    def test_error_handling_invalid_image(self):
        """Test error handling with invalid image"""
        # Create an invalid image file
        invalid_image_path = os.path.join(self.temp_dir, 'invalid.jpg')
        with open(invalid_image_path, 'w') as f:
            f.write('not an image')
        
        with self.assertRaises(ValueError):
            self.detector.visualize_detections(invalid_image_path)


class TestClothingDetectorIntegration(unittest.TestCase):
    """Integration tests for ClothingDetector"""
    
    def setUp(self):
        """Set up integration test fixtures"""
        self.detector = ClothingDetector()
        self.temp_dir = tempfile.mkdtemp()
    
    def tearDown(self):
        """Clean up integration test fixtures"""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    @unittest.skipUnless(os.environ.get('RUN_INTEGRATION_TESTS'), 
                        "Set RUN_INTEGRATION_TESTS to run integration tests")
    def test_real_image_detection(self):
        """Test detection on a real image (requires actual model and image)"""
        # This test requires a real image file and model
        # It's skipped by default and only runs when explicitly enabled
        
        # Create a simple test image with some colored rectangles
        image = np.zeros((480, 640, 3), dtype=np.uint8)
        
        # Add some colored rectangles to simulate clothing items
        cv2.rectangle(image, (100, 100), (200, 200), (255, 0, 0), -1)  # Red rectangle
        cv2.rectangle(image, (300, 250), (400, 350), (0, 255, 0), -1)  # Green rectangle
        
        test_image_path = os.path.join(self.temp_dir, 'test_clothing.jpg')
        cv2.imwrite(test_image_path, image)
        
        # Test detection (may not find actual clothing items with pretrained model)
        detections = self.detector.detect_clothing(test_image_path)
        self.assertIsInstance(detections, list)
        
        # Test wardrobe summary
        summary = self.detector.get_wardrobe_summary(test_image_path)
        self.assertIsInstance(summary, dict)
        self.assertIn('total_items', summary)
        self.assertIn('categories', summary)
        self.assertIn('items', summary)


def run_tests():
    """Run all tests"""
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add test cases
    suite.addTests(loader.loadTestsFromTestCase(TestClothingDetector))
    suite.addTests(loader.loadTestsFromTestCase(TestClothingDetectorIntegration))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result.wasSuccessful()


if __name__ == '__main__':
    print("=== SecureStyle AI - Clothing Detection Test Suite ===\n")
    
    success = run_tests()
    
    if success:
        print("\n=== All tests passed! ===")
        print("Clothing detection module is working correctly.")
    else:
        print("\n=== Some tests failed! ===")
        print("Please check the output above for details.")
    
    exit(0 if success else 1)
