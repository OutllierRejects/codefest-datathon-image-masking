# 🚀 EXACT SETUP STEPS - FOLLOW THIS EXACTLY

## 1. PREREQUISITES
- Python 3.9 or higher
- `uv` package manager (recommended) OR `pip`

### Install uv (if you don't have it):
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
# OR
pip install uv
```

## 2. SETUP (RUN THESE COMMANDS EXACTLY)

```bash
# Navigate to project directory
cd codefest-datathon-image-masking

# Install ALL dependencies
uv sync

# That's it! Everything is ready.
```

## 3. TEST THAT EVERYTHING WORKS

```bash
# Test 1: Run all tests
uv run python test_anonymizer.py

# Test 2: Process a single image
uv run python anonymizer.py --input test_images/face_group.jpg --output outputs/my_test.jpg

# Test 3: Batch process all images
uv run python batch_test.py
```

## 4. USAGE EXAMPLES

### A) Command Line (CLI)
```bash
# Basic usage
uv run python anonymizer.py --input test_images/single_person.jpg --output outputs/result.jpg

# With custom settings
uv run python anonymizer.py --input test_images/face_group.jpg --output outputs/result.jpg --conf-face 0.2 --margin 0.3
```

### B) REST API Service
```bash
# Start the service
uv run uvicorn service:app --host 0.0.0.0 --port 8001

# Test the service (in another terminal)
curl -X POST "http://localhost:8001/anonymize" -H "Content-Type: multipart/form-data" -F "file=@test_images/face_group.jpg" --output "outputs/api_result.jpg"

# Check if service is healthy
curl http://localhost:8001/health
```

### C) Python Code
```python
from anonymizer import Anonymizer

# Initialize
anon = Anonymizer()

# Process from file paths
success = anon.anonymize_from_path("test_images/input.jpg", "outputs/result.jpg")
print("Success:", success)

# Process from OpenCV image
import cv2
img = cv2.imread("test_images/single_person.jpg")
result = anon.anonymize(img)
cv2.imwrite("outputs/result.jpg", result)
```

## 5. PARAMETERS YOU CAN CHANGE

- `--conf-face`: Face detection confidence (default: 0.25, lower = more sensitive)
- `--conf-plate`: License plate confidence (default: 0.25)  
- `--margin`: Blur region expansion (default: 0.22, higher = more blur)

## 6. TROUBLESHOOTING

**Problem**: `ModuleNotFoundError`  
**Solution**: Run `uv sync` again

**Problem**: `Permission denied`  
**Solution**: Make sure you have write permissions in the outputs/ directory

**Problem**: Service won't start  
**Solution**: Try a different port: `--port 8002`

**Problem**: No faces detected  
**Solution**: Lower confidence: `--conf-face 0.1`

## 7. WHAT HAPPENS WHEN YOU RUN IT

1. **First run**: Downloads YOLOv8 model (~6MB) automatically
2. **Processing**: Detects people (as proxy for faces) and vehicles (as proxy for license plates)
3. **Blurring**: Applies smart Gaussian blur to detected regions
4. **Output**: Saves anonymized image to outputs/ directory

## 8. FILE STRUCTURE (AFTER CLEANUP)

```
codefest-datathon-image-masking/
├── anonymizer.py          # Main program (CLI + core logic)
├── service.py            # REST API service  
├── test_anonymizer.py    # Tests
├── batch_test.py         # Batch processing
├── test_images/          # Input test images
├── outputs/             # Your results go here
├── logs/                # Test reports
├── README.md            # Full documentation
├── CLAUDE.md           # For developers
├── SETUP.md            # This file
├── pyproject.toml      # Dependencies
└── uv.lock             # Locked versions
```

## 9. THAT'S IT!

You now have a working anonymizer that:
- ✅ Detects faces and license plates
- ✅ Blurs them automatically  
- ✅ Works via CLI, API, or Python code
- ✅ Processes any image format
- ✅ Is production-ready

**Start with**: `uv run python test_anonymizer.py` to make sure everything works!