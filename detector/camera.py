import cv2
import threading
import time
import os
from queue import Queue
from collections import deque
from config import Config
from detector import MobileNetDetector
from notifier import Notifier


class Camera(threading.Thread):
    def __init__(self, detector, notifier):
        super().__init__(daemon=False)
        self.detector = detector
        self.notifier = notifier
        self.cap = None
        self.running = False
        self.frame_queue = Queue(maxsize=1)
        self.last_jpeg = None
        self.detection_status = {
            'detected': False,
            'class': None,
            'confidence': 0.0,
            'count': 0,
            'timestamp': 'Never'
        }
        self.status_lock = threading.Lock()
        self.frame_count = 0
        self.prev_gray = None
        # Video recording buffer (5 seconds at ~10 fps = 50 frames)
        self.frame_buffer = deque(maxlen=50)
        self.recording = False
        self.record_frames = []
        self.record_start_time = 0
        self.fps = 10.0

    def run(self):
        """Main camera loop."""
        self.running = True
        self.cap = cv2.VideoCapture(Config.WEBCAM_INDEX)
        
        if not self.cap.isOpened():
            print("[CAMERA] Failed to open webcam")
            self.running = False
            return

        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, Config.WIDTH)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, Config.HEIGHT)

        print("[CAMERA] Camera started")

        while self.running:
            ret, frame = self.cap.read()
            
            if not ret:
                print("[CAMERA] Failed to read frame")
                break

            frame = cv2.resize(frame, (Config.WIDTH, Config.HEIGHT))
            self.frame_count += 1

            # Add frame to circular buffer
            self.frame_buffer.append(frame.copy())

            # Motion detection pre-check
            motion_detected = self._detect_motion(frame)

            # Run inference if motion detected or every INFER_EVERY frames
            should_infer = motion_detected or (self.frame_count % Config.INFER_EVERY == 0)

            if should_infer:
                annotated_frame, detection_status = self.detector.detect(frame)
                
                with self.status_lock:
                    if detection_status['detected']:
                        self.detection_status = {
                            'detected': True,
                            'class': detection_status['class'],
                            'confidence': detection_status['confidence'],
                            'count': detection_status['count'],
                            'timestamp': time.strftime('%Y-%m-%d %H:%M:%S')
                        }
                        
                        # Start recording if not already recording
                        if not self.recording:
                            self.recording = True
                            self.record_start_time = time.time()
                            # Copy buffer frames to recording
                            self.record_frames = list(self.frame_buffer)
                            print(f"[CAMERA] Started recording clip for {detection_status['class']}")
                    else:
                        self.detection_status['detected'] = False
            else:
                annotated_frame = frame
            
            # Continue recording if active
            if self.recording:
                self.record_frames.append(annotated_frame.copy())
                # Stop after 10 seconds
                if time.time() - self.record_start_time >= 10.0:
                    self.recording = False
                    # Generate video clip in background thread
                    thread = threading.Thread(
                        target=self._save_and_send_clip,
                        args=(self.record_frames[:], self.detection_status.copy()),
                        daemon=True
                    )
                    thread.start()
                    self.record_frames = []

            # Encode frame to JPEG
            _, jpeg = cv2.imencode('.jpg', annotated_frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
            self.last_jpeg = jpeg.tobytes()

            # Push to queue (non-blocking)
            try:
                self.frame_queue.put_nowait(self.last_jpeg)
            except:
                pass

        self.cap.release()
        self.running = False
        print("[CAMERA] Camera stopped")

    def _detect_motion(self, frame):
        """Detect motion using frame differencing."""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.GaussianBlur(gray, (21, 21), 0)

        if self.prev_gray is None:
            self.prev_gray = gray
            return False

        delta = cv2.absdiff(self.prev_gray, gray)
        thresh = cv2.threshold(delta, 25, 255, cv2.THRESH_BINARY)[1]
        thresh = cv2.dilate(thresh, None, iterations=2)

        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        motion_area = sum(cv2.contourArea(c) for c in contours)
        self.prev_gray = gray

        return motion_area > Config.MOTION_THRESHOLD

    def mjpeg_generator(self):
        """Generator for MJPEG stream."""
        while self.running:
            if self.last_jpeg:
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n'
                       b'Content-Length: ' + str(len(self.last_jpeg)).encode() + b'\r\n\r\n'
                       + self.last_jpeg + b'\r\n')
            time.sleep(0.03)  # ~30 FPS

    def get_last_jpeg(self):
        """Get the last JPEG frame."""
        return self.last_jpeg

    def get_detection_status(self):
        """Get the current detection status."""
        with self.status_lock:
            return self.detection_status.copy()

    def _save_and_send_clip(self, frames, detection_status):
        """Save video clip and send notification."""
        if not frames:
            return
        
        try:
            # Create clips directory if it doesn't exist
            os.makedirs('clips', exist_ok=True)
            
            # Generate filename with timestamp
            timestamp = time.strftime('%Y%m%d_%H%M%S')
            video_path = f"clips/detection_{timestamp}.mp4"
            
            # Create video writer with MP4 codec
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(video_path, fourcc, self.fps, (Config.WIDTH, Config.HEIGHT))
            
            # Write all frames
            for frame in frames:
                out.write(frame)
            
            out.release()
            print(f"[CAMERA] Saved clip: {video_path}")
            
            # Send notification with video
            self.notifier.notify_detection({
                'class': detection_status['class'],
                'confidence': detection_status['confidence'],
                'timestamp': detection_status['timestamp'],
                'video_path': video_path
            })
        except Exception as e:
            print(f"[CAMERA] Error saving clip: {e}")

    def stop(self):
        """Stop the camera thread."""
        self.running = False
        self.join(timeout=5)
