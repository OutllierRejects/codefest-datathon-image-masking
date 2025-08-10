#!/usr/bin/env python3
"""
Batch testing script for the anonymizer
Tests multiple images and generates a detailed report
"""

import os
import time
import cv2
from pathlib import Path
from anonymizer import Anonymizer

def test_all_images():
    """Test anonymizer on all images in test_images directory"""
    
    # Initialize anonymizer once
    print("🔄 Initializing anonymizer...")
    start_init = time.time()
    anon = Anonymizer()
    init_time = time.time() - start_init
    print(f"✅ Anonymizer initialized in {init_time:.2f}s\n")
    
    # Get all image files
    test_dir = Path("test_images")
    if not test_dir.exists():
        print("❌ test_images directory not found")
        return
    
    image_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff'}
    image_files = [f for f in test_dir.iterdir() 
                   if f.suffix.lower() in image_extensions]
    
    if not image_files:
        print("❌ No images found in test_images directory")
        return
    
    print(f"📸 Found {len(image_files)} test images\n")
    
    # Test each image
    results = []
    total_processing_time = 0
    
    for i, image_path in enumerate(sorted(image_files), 1):
        print(f"[{i}/{len(image_files)}] Testing {image_path.name}...")
        
        try:
            # Load image to get dimensions
            img = cv2.imread(str(image_path))
            if img is None:
                print(f"   ❌ Could not load {image_path.name}")
                continue
                
            height, width = img.shape[:2]
            file_size = image_path.stat().st_size
            
            # Process image
            output_path = Path("outputs") / f"anonymized_{image_path.name}"
            
            start_time = time.time()
            success = anon.anonymize_from_path(str(image_path), str(output_path))
            processing_time = time.time() - start_time
            
            if success:
                total_processing_time += processing_time
                results.append({
                    'filename': image_path.name,
                    'dimensions': f"{width}x{height}",
                    'file_size_kb': round(file_size / 1024, 1),
                    'processing_time': round(processing_time, 2),
                    'status': 'Success'
                })
                print(f"   ✅ Processed in {processing_time:.2f}s")
            else:
                results.append({
                    'filename': image_path.name,
                    'dimensions': f"{width}x{height}",
                    'file_size_kb': round(file_size / 1024, 1),
                    'processing_time': 0,
                    'status': 'Failed'
                })
                print(f"   ❌ Processing failed")
                
        except Exception as e:
            print(f"   ❌ Error: {e}")
            results.append({
                'filename': image_path.name,
                'dimensions': 'Unknown',
                'file_size_kb': 0,
                'processing_time': 0,
                'status': f'Error: {str(e)[:50]}'
            })
    
    # Generate report
    print("\n" + "="*80)
    print("📊 BATCH PROCESSING REPORT")
    print("="*80)
    
    successful = len([r for r in results if r['status'] == 'Success'])
    failed = len(results) - successful
    
    print(f"Total Images Processed: {len(results)}")
    print(f"Successful: {successful}")
    print(f"Failed: {failed}")
    print(f"Success Rate: {(successful/len(results)*100):.1f}%")
    print(f"Total Processing Time: {total_processing_time:.2f}s")
    if successful > 0:
        print(f"Average Time per Image: {(total_processing_time/successful):.2f}s")
    print()
    
    # Detailed results table
    print("DETAILED RESULTS:")
    print("-" * 80)
    print(f"{'Filename':<20} {'Dimensions':<12} {'Size(KB)':<10} {'Time(s)':<8} {'Status'}")
    print("-" * 80)
    
    for result in results:
        print(f"{result['filename']:<20} {result['dimensions']:<12} "
              f"{result['file_size_kb']:<10} {result['processing_time']:<8} {result['status']}")
    
    print("-" * 80)
    
    # Save report to file
    report_path = Path("logs") / "batch_test_report.txt"
    report_path.parent.mkdir(exist_ok=True)
    
    with open(report_path, 'w') as f:
        f.write("ANONYMIZER BATCH TEST REPORT\n")
        f.write("=" * 50 + "\n\n")
        f.write(f"Test Date: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Total Images: {len(results)}\n")
        f.write(f"Successful: {successful}\n")
        f.write(f"Failed: {failed}\n")
        f.write(f"Success Rate: {(successful/len(results)*100):.1f}%\n")
        f.write(f"Total Processing Time: {total_processing_time:.2f}s\n")
        if successful > 0:
            f.write(f"Average Time per Image: {(total_processing_time/successful):.2f}s\n")
        f.write("\nDETAILED RESULTS:\n")
        for result in results:
            f.write(f"{result['filename']}: {result['status']} - "
                   f"{result['dimensions']} - {result['processing_time']}s\n")
    
    print(f"\n📄 Report saved to: {report_path}")
    
    return results

if __name__ == "__main__":
    print("🚀 Starting Batch Anonymizer Testing\n")
    results = test_all_images()
    if results:
        print(f"\n🎉 Batch testing completed! Check outputs/ directory for results.")
    else:
        print("\n❌ Batch testing failed.")