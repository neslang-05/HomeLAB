import cv2
import numpy as np
from config import Config, CLASSES


class MobileNetDetector:
    def __init__(self):
        """Initialize the MobileNet-SSD detector."""
        self.net = cv2.dnn.readNetFromCaffe(
            Config.MODEL_PROTOTXT,
            Config.MODEL_CAFFEMODEL
        )
        self.target_class_id = CLASSES.index(Config.TARGET_CLASS) if Config.TARGET_CLASS in CLASSES else -1
        self.confidence_threshold = 0.5

    def detect(self, frame):
        """
        Run inference on a frame and detect objects.
        
        Args:
            frame: Input image frame
            
        Returns:
            annotated_frame: Frame with bounding boxes drawn
            detection_status: Dict with detection info
        """
        h, w = frame.shape[:2]
        blob = cv2.dnn.blobFromImage(frame, 0.007843, (300, 300), 127.5)
        self.net.setInput(blob)
        detections = self.net.forward()

        annotated_frame = frame.copy()
        detection_status = {
            'detected': False,
            'class': None,
            'confidence': 0.0,
            'count': 0
        }

        # Parse detections
        for i in range(detections.shape[2]):
            confidence = detections[0, 0, i, 2]

            if confidence < self.confidence_threshold:
                continue

            class_id = int(detections[0, 0, i, 1])
            
            # Only report target class
            if class_id != self.target_class_id:
                continue

            detection_status['detected'] = True
            detection_status['class'] = Config.TARGET_CLASS
            detection_status['confidence'] = float(confidence)
            detection_status['count'] += 1

            # Draw bounding box
            box = detections[0, 0, i, 3:7] * np.array([w, h, w, h])
            (startX, startY, endX, endY) = box.astype('int')

            label = f"{Config.TARGET_CLASS}: {confidence:.2f}"
            cv2.rectangle(annotated_frame, (startX, startY), (endX, endY), (0, 255, 0), 2)
            cv2.putText(
                annotated_frame, label,
                (startX, startY - 10),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2
            )

        return annotated_frame, detection_status
