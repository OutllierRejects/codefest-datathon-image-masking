# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Development Commands

### Environment Setup
```bash
# Install dependencies (preferred)
uv sync

# Install specific packages if needed
uv add <package-name>
```

### Testing Commands
```bash
# Run comprehensive test suite
uv run python test_anonymizer.py

# Run batch processing tests on multiple images
uv run python batch_test.py

# Test CLI with specific parameters
uv run python anonymizer.py --input test_images/face_group.jpg --output outputs/result.jpg --conf-face 0.25
```

### Service Commands
```bash
# Start primary YOLOv8-based service
uv run uvicorn service:app --host 0.0.0.0 --port 8001

# Start alternative RetinaFace-based service (from main.py)
uv run python main.py --serve

# Test service health
curl http://localhost:8001/health
```

### Development Utilities
```bash
# CLI help and parameter documentation
uv run python anonymizer.py --help

# Process individual images for testing
uv run python anonymizer.py -i test_images/single_person.jpg -o outputs/test.jpg
```

## Architecture Overview

### Core Anonymization System
The project implements a **dual-approach anonymization architecture**:

1. **Primary Implementation (anonymizer.py)**: Uses YOLOv8 person detection as proxy for faces, estimates license plate locations from vehicle detections
2. **Alternative Implementation (main.py)**: Uses RetinaFace for precise face detection, includes vendor code integration from GitHub

### Key Architectural Patterns

**Detection Strategy**:
- Face detection via YOLOv8 person detection (COCO class 0), targeting upper 30% of person bounding box
- License plate detection via vehicle detection (COCO classes 2,3,5,7), estimating plate position in lower vehicle area
- RetinaFace alternative provides more precise facial feature detection but requires external repository cloning

**Service Layer Design**:
- `Anonymizer` class provides core business logic with configurable parameters
- `service.py` implements REST API with global singleton model loading to prevent reload overhead
- Separation of concerns: detection logic, blurring algorithms, and web service boundaries

**Model Management**:
- Automatic model downloading on first run (YOLOv8n.pt ~6MB)
- Alternative RetinaFace models downloaded from Hugging Face Hub (py-feat/retinaface)
- Vendor code integration pattern for external dependencies (biubug6/Pytorch_Retinaface)

### Processing Pipeline Architecture
1. **Image Input**: Multi-format support (JPG, PNG, BMP, TIFF) with validation
2. **Detection Phase**: Dual detection (faces + license plates) with configurable confidence thresholds
3. **Anonymization Phase**: Adaptive Gaussian blur with kernel sizing based on detection dimensions
4. **Output Generation**: JPEG encoding with quality control for web services

### Integration Patterns

**Training Pipeline Integration (training_hook.py)**:
- `AnonymizingReader` class enables privacy-preserving ML training
- Dataset wrapper pattern that anonymizes images during data loading
- Maintains training pipeline compatibility while ensuring privacy

**Testing Architecture**:
- Three-tier testing: unit tests, integration tests, batch performance tests
- Organized test data structure: `test_images/` → `outputs/` → `logs/`
- Performance metrics collection with timing and success rate tracking

## Configuration Parameters

### Model Configuration
- `conf_face`: Face detection confidence (default: 0.25, lower = more sensitive)
- `conf_plate`: License plate confidence (default: 0.25)
- `iou`: Intersection over Union threshold (default: 0.45)
- `margin`: Blur region expansion factor (default: 0.22)

### Service Configuration
- **Primary Service**: Port 8001, YOLOv8-based
- **Alternative Service**: Port 8000, RetinaFace-based
- **Health Endpoint**: `/health` for load balancer integration
- **Process Endpoint**: `/anonymize` for image processing

## Development Notes

### Model Initialization Patterns
- Models are loaded once during service startup to minimize latency
- First run will download required models automatically
- Alternative implementations require different model sources (Hugging Face vs GitHub)

### Error Handling Strategy
- Input validation occurs at service boundary (file type, corruption checks)
- Processing errors are logged but don't crash the service
- HTTP status codes properly mapped (400 for client errors, 500 for server errors)

### Performance Considerations
- Average processing: 2-6 seconds per image (size dependent)
- Model loading: 3-5 seconds (one-time cost)
- Memory usage: 2-4GB (including PyTorch and models)
- GPU acceleration optional, CPU fallback supported

### Testing Data Organization
- Use images in `test_images/` for consistent testing
- Results automatically saved to `outputs/` directory
- Performance reports generated in `logs/` directory
- Batch testing provides comprehensive metrics across image types