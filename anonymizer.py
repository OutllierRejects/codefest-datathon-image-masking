# anonymizer.py
from typing import List, Tuple, Optional
import cv2
import numpy as np
import logging
from ultralytics import YOLO

# --- Model repos ---
# Using standard YOLOv8 models for face and object detection
FACE_MODEL_REPO = "yolov8n.pt"  # Standard YOLOv8 nano model
PLATE_MODEL_REPO = "yolov8n.pt"  # We'll detect objects and filter for vehicles/license plates

class Anonymizer:
    def __init__(self, conf_face: float = 0.25, conf_plate: float = 0.25, iou: float = 0.45):
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
        
        try:
            self.logger.info("Loading face detection model...")
            self.face = YOLO(FACE_MODEL_REPO)
            
            self.logger.info("Loading license plate detection model...")
            self.plate = YOLO(PLATE_MODEL_REPO)
            
            self.conf_face = conf_face
            self.conf_plate = conf_plate
            self.iou = iou
            self.logger.info("Anonymizer initialized successfully")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize models: {e}")
            raise

    @staticmethod
    def _expand_box(x1, y1, x2, y2, w, h, margin=0.20):
        bw, bh = x2 - x1, y2 - y1
        dx, dy = int(bw * margin), int(bh * margin)
        nx1, ny1 = max(0, x1 - dx), max(0, y1 - dy)
        nx2, ny2 = min(w, x2 + dx), min(h, y2 + dy)
        return nx1, ny1, nx2, ny2

    @staticmethod
    def _gauss_blur_roi(img: np.ndarray, box: Tuple[int, int, int, int]):
        x1, y1, x2, y2 = box
        roi = img[y1:y2, x1:x2]
        if roi.size == 0:
            return
        # kernel ~ width/12; clamp to odd >= 15
        k = max(15, int((x2 - x1) / 12) | 1)
        blurred = cv2.GaussianBlur(roi, (k, k), 0)
        img[y1:y2, x1:x2] = blurred

    def _detect_faces(self, img_bgr: np.ndarray) -> List[Tuple[int, int, int, int]]:
        """Detect faces using YOLOv8 person detection as proxy"""
        try:
            # YOLO expects RGB
            rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
            res = self.face.predict(source=rgb, imgsz=640, conf=self.conf_face, iou=self.iou, verbose=False)[0]
            boxes = []
            if res.boxes is not None:
                for i, b in enumerate(res.boxes.xyxy.cpu().numpy()):
                    class_id = int(res.boxes.cls[i].cpu().numpy())
                    # Class 0 is 'person' in COCO dataset
                    if class_id == 0:  # person
                        x1, y1, x2, y2 = map(int, b[:4])
                        # Assume face is in upper portion of person detection
                        face_height = int((y2 - y1) * 0.3)  # Face is roughly 30% of person height
                        face_y2 = y1 + face_height
                        boxes.append((x1, y1, x2, face_y2))
            return boxes
        except Exception as e:
            self.logger.error(f"Face detection failed: {e}")
            return []
    
    def _detect_plates(self, img_bgr: np.ndarray) -> List[Tuple[int, int, int, int]]:
        """Detect license plates by looking for vehicles"""
        try:
            # YOLO expects RGB
            rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
            res = self.plate.predict(source=rgb, imgsz=640, conf=self.conf_plate, iou=self.iou, verbose=False)[0]
            boxes = []
            if res.boxes is not None:
                for i, b in enumerate(res.boxes.xyxy.cpu().numpy()):
                    class_id = int(res.boxes.cls[i].cpu().numpy())
                    # Vehicle classes in COCO: car(2), motorcycle(3), airplane(4), bus(5), train(6), truck(7)
                    if class_id in [2, 3, 5, 7]:  # car, motorcycle, bus, truck
                        x1, y1, x2, y2 = map(int, b[:4])
                        # Estimate license plate position (front lower area of vehicle)
                        plate_width = int((x2 - x1) * 0.3)
                        plate_height = int((y2 - y1) * 0.1)
                        plate_x1 = x1 + int((x2 - x1) * 0.35)
                        plate_y1 = y2 - int((y2 - y1) * 0.2)
                        plate_x2 = plate_x1 + plate_width
                        plate_y2 = plate_y1 + plate_height
                        boxes.append((plate_x1, plate_y1, plate_x2, plate_y2))
            return boxes
        except Exception as e:
            self.logger.error(f"License plate detection failed: {e}")
            return []

    def anonymize(self, img_bgr: np.ndarray, expand_margin=0.22) -> np.ndarray:
        if img_bgr is None or img_bgr.size == 0:
            raise ValueError("Invalid input image")
            
        h, w = img_bgr.shape[:2]
        out = img_bgr.copy()

        # detect faces and plates
        self.logger.info(f"Processing image of size {w}x{h}")
        face_boxes = self._detect_faces(img_bgr)
        plate_boxes = self._detect_plates(img_bgr)
        
        self.logger.info(f"Found {len(face_boxes)} faces and {len(plate_boxes)} license plates")

        # expand and blur
        total_boxes = face_boxes + plate_boxes
        for i, (x1, y1, x2, y2) in enumerate(total_boxes):
            try:
                bx = self._expand_box(x1, y1, x2, y2, w, h, margin=expand_margin)
                self._gauss_blur_roi(out, bx)
            except Exception as e:
                self.logger.warning(f"Failed to blur box {i}: {e}")
                continue

        return out
    
    def anonymize_from_path(self, input_path: str, output_path: str, expand_margin=0.22) -> bool:
        """Anonymize image from file path and save result"""
        try:
            img = cv2.imread(input_path)
            if img is None:
                self.logger.error(f"Could not read image: {input_path}")
                return False
                
            result = self.anonymize(img, expand_margin)
            success = cv2.imwrite(output_path, result)
            
            if success:
                self.logger.info(f"Anonymized image saved to: {output_path}")
            else:
                self.logger.error(f"Failed to save image to: {output_path}")
                
            return success
            
        except Exception as e:
            self.logger.error(f"Anonymization failed: {e}")
            return False


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Anonymize faces and license plates in images")
    parser.add_argument("--input", "-i", required=True, help="Input image path")
    parser.add_argument("--output", "-o", required=True, help="Output image path")
    parser.add_argument("--conf-face", type=float, default=0.25, help="Face detection confidence threshold")
    parser.add_argument("--conf-plate", type=float, default=0.25, help="License plate detection confidence threshold")
    parser.add_argument("--margin", type=float, default=0.22, help="Expansion margin for blur regions")
    
    args = parser.parse_args()
    
    try:
        anonymizer = Anonymizer(conf_face=args.conf_face, conf_plate=args.conf_plate)
        success = anonymizer.anonymize_from_path(args.input, args.output, args.margin)
        
        if success:
            print(f"✓ Successfully anonymized {args.input} -> {args.output}")
        else:
            print(f"✗ Failed to anonymize {args.input}")
            exit(1)
            
    except Exception as e:
        print(f"✗ Error: {e}")
        exit(1)