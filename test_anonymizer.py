# test_anonymizer.py
import cv2
import os
import sys
import time
from pathlib import Path
from anonymizer import Anonymizer

def test_basic_functionality():
    """Test basic anonymization functionality"""
    print("=== Testing Basic Functionality ===")
    
    # Check if input image exists
    test_image = "test_images/input.jpg"
    if not os.path.exists(test_image):
        print("❌ Error: test image not found")
        return False
    
    try:
        # Initialize anonymizer
        print("Initializing anonymizer...")
        anon = Anonymizer()
        
        # Load image
        print("Loading input image...")
        img = cv2.imread(test_image)
        if img is None:
            print(f"❌ Error: Could not read {test_image}")
            return False
        
        print(f"Image loaded: {img.shape[1]}x{img.shape[0]} pixels")
        
        # Process image
        print("Processing image with anonymizer...")
        start_time = time.time()
        out = anon.anonymize(img)
        processing_time = time.time() - start_time
        
        # Save result
        output_path = "output_anonymized.jpg"
        success = cv2.imwrite(output_path, out)
        
        if success:
            print(f"✅ Successfully processed and saved to {output_path}")
            print(f"Processing time: {processing_time:.2f} seconds")
            return True
        else:
            print(f"❌ Failed to save output image")
            return False
            
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        return False

def test_cli_functionality():
    """Test CLI functionality"""
    print("\n=== Testing CLI Functionality ===")
    
    test_image = "test_images/input.jpg"
    if not os.path.exists(test_image):
        print("❌ Skipping CLI test: test image not found")
        return False
    
    try:
        # Test the anonymize_from_path method
        anon = Anonymizer()
        success = anon.anonymize_from_path(test_image, "outputs/output_cli_test.jpg")
        
        if success and os.path.exists("outputs/output_cli_test.jpg"):
            print("✅ CLI functionality test passed")
            return True
        else:
            print("❌ CLI functionality test failed")
            return False
            
    except Exception as e:
        print(f"❌ CLI test failed with error: {e}")
        return False

def test_error_handling():
    """Test error handling"""
    print("\n=== Testing Error Handling ===")
    
    try:
        anon = Anonymizer()
        
        # Test with invalid image path
        result = anon.anonymize_from_path("nonexistent.jpg", "output.jpg")
        if not result:
            print("✅ Correctly handled invalid input path")
        else:
            print("❌ Should have failed with invalid input path")
            return False
        
        # Test with None image
        try:
            anon.anonymize(None)
            print("❌ Should have raised error with None image")
            return False
        except ValueError:
            print("✅ Correctly handled None image input")
        
        return True
        
    except Exception as e:
        print(f"❌ Error handling test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 Starting Anonymizer Tests\n")
    
    tests = [
        test_basic_functionality,
        test_cli_functionality,
        test_error_handling
    ]
    
    passed = 0
    total = len(tests)
    
    for test_func in tests:
        if test_func():
            passed += 1
    
    print(f"\n📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed!")
        return 0
    else:
        print("❌ Some tests failed")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)