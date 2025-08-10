# 🎭 Privacy-First Image Anonymizer

> **Privacy-first image anonymization pipeline with face and license plate detection**

A robust, production-ready anonymization system that automatically detects and blurs faces and license plates in images using YOLOv8 models.

## 🚀 Features

- **Dual Detection**: Automatically detects faces and license plates
- **Smart Blurring**: Adaptive Gaussian blur based on detection size
- **Multiple Interfaces**: CLI, Python API, and REST service
- **Production Ready**: Comprehensive error handling, logging, and validation
- **Fast Processing**: Optimized YOLOv8 models for quick inference
- **Batch Processing**: Process multiple images efficiently

## 📋 Quick Start

### Prerequisites

- Python 3.9+
- `uv` package manager (recommended) or `pip`

### Installation

```bash
# Clone the repository
git clone <your-repo-url>
cd codefest-datathon-image-masking

# Install dependencies
uv sync
# OR with pip: pip install -r requirements.txt
```

### 🎯 Usage

#### 1. Command Line Interface (CLI)

```bash
# Basic usage
uv run python anonymizer.py --input test_images/face_group.jpg --output outputs/result.jpg

# With custom parameters
uv run python anonymizer.py \
  --input test_images/single_person.jpg \
  --output outputs/anonymized.jpg \
  --conf-face 0.3 \
  --conf-plate 0.25 \
  --margin 0.22
```

#### 2. Python API

```python
from anonymizer import Anonymizer
import cv2

# Initialize anonymizer
anon = Anonymizer(conf_face=0.25, conf_plate=0.25)

# Process image from array
img = cv2.imread("test_images/face_group.jpg")
result = anon.anonymize(img)
cv2.imwrite("outputs/result.jpg", result)

# Process image from file path
success = anon.anonymize_from_path("input.jpg", "output.jpg")
```

#### 3. REST API Service

```bash
# Start the service
uv run uvicorn service:app --host 0.0.0.0 --port 8001

# Test the service
curl -X POST "http://localhost:8001/anonymize" \
     -H "Content-Type: multipart/form-data" \
     -F "file=@test_images/face_group.jpg" \
     --output "outputs/api_result.jpg"

# Check service health
curl http://localhost:8001/health
```

## 🧪 Testing

### Run Comprehensive Tests

```bash
# Run all tests
uv run python test_anonymizer.py

# Batch test multiple images
uv run python batch_test.py
```

### Test Results

The system has been tested with various image types:
- ✅ Single person portraits
- ✅ Group photos with multiple faces
- ✅ Street scenes with vehicles
- ✅ Various image sizes and formats

## 📁 Project Structure

```
codefest-datathon-image-masking/
├── anonymizer.py          # Main anonymizer class with CLI
├── service.py            # FastAPI REST service
├── test_anonymizer.py    # Comprehensive test suite
├── batch_test.py         # Batch testing script
├── main.py              # Alternative RetinaFace implementation
├── training_hook.py     # Training utilities
├── pyproject.toml       # Project dependencies
├── test_images/         # Test input images
├── outputs/            # Processed output images
├── logs/               # Test reports and logs
└── README.md           # This file
```

## ⚙️ Configuration

### Model Parameters

- `conf_face`: Face detection confidence threshold (default: 0.25)
- `conf_plate`: License plate detection confidence threshold (default: 0.25)
- `iou`: Intersection over Union threshold (default: 0.45)
- `margin`: Blur region expansion margin (default: 0.22)

### Detection Models

- **Face Detection**: Uses YOLOv8 person detection as proxy for faces
- **License Plate Detection**: Detects vehicles and estimates plate locations
- **Models**: Standard YOLOv8n (nano) for fast inference

## 🔧 Advanced Usage

### Custom Model Configuration

```python
# Initialize with custom parameters
anonymizer = Anonymizer(
    conf_face=0.3,      # Higher confidence for faces
    conf_plate=0.2,     # Lower confidence for plates
    iou=0.5            # Higher IoU threshold
)
```

### Batch Processing

```python
from pathlib import Path
from anonymizer import Anonymizer

anon = Anonymizer()
test_dir = Path("test_images")

for image_path in test_dir.glob("*.jpg"):
    output_path = Path("outputs") / f"anon_{image_path.name}"
    success = anon.anonymize_from_path(str(image_path), str(output_path))
    print(f"{'✅' if success else '❌'} {image_path.name}")
```

## 📊 Performance

- **Average Processing Time**: ~2-6 seconds per image (depends on image size)
- **Model Loading**: ~3-5 seconds (one-time initialization)
- **Memory Usage**: ~2-4GB (including PyTorch and YOLO models)
- **Supported Formats**: JPG, PNG, BMP, TIFF

## 🐛 Troubleshooting

### Common Issues

1. **ModuleNotFoundError**: Run `uv sync` to install dependencies
2. **CUDA Issues**: The system works on CPU, GPU acceleration optional
3. **Memory Errors**: Use smaller images or increase system memory
4. **Model Download**: First run downloads YOLOv8 models (~6MB)

### Debug Mode

Enable debug logging:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Make your changes and test thoroughly
4. Commit: `git commit -m 'Add amazing feature'`
5. Push: `git push origin feature/amazing-feature`
6. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- [Ultralytics YOLOv8](https://github.com/ultralytics/ultralytics) for object detection
- [OpenCV](https://opencv.org/) for image processing
- [FastAPI](https://fastapi.tiangolo.com/) for the REST API framework

---

**Built with ❤️ for privacy and security**