import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Web Server
    HOST = os.getenv('HOST', '0.0.0.0')
    PORT = int(os.getenv('PORT', 5000))
    AUTH_USER = os.getenv('AUTH_USER', 'admin')
    AUTH_PASS = os.getenv('AUTH_PASS', 'changeme')

    # Camera
    WEBCAM_INDEX = int(os.getenv('WEBCAM_INDEX', 0))
    WIDTH = int(os.getenv('WIDTH', 320))
    HEIGHT = int(os.getenv('HEIGHT', 240))

    # Detection
    TARGET_CLASS = os.getenv('TARGET_CLASS', 'person')
    INFER_EVERY = int(os.getenv('INFER_EVERY', 3))
    MOTION_THRESHOLD = int(os.getenv('MOTION_THRESHOLD', 10000))

    # Email
    SMTP_SERVER = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
    SMTP_PORT = int(os.getenv('SMTP_PORT', 587))
    SMTP_USER = os.getenv('SMTP_USER', '')
    SMTP_PASS = os.getenv('SMTP_PASS', '')
    EMAIL_FROM = os.getenv('EMAIL_FROM', '')
    EMAIL_TO = os.getenv('EMAIL_TO', '')
    DEBOUNCE_SECONDS = int(os.getenv('DEBOUNCE_SECONDS', 30))

    # Model paths
    MODEL_PROTOTXT = os.getenv('MODEL_PROTOTXT', './model/MobileNetSSD_deploy.prototxt')
    MODEL_CAFFEMODEL = os.getenv('MODEL_CAFFEMODEL', './model/MobileNetSSD_deploy.caffemodel')

# MobileNet-SSD classes
CLASSES = [
    "background", "aeroplane", "bicycle", "bird", "boat", "bottle", "bus", "car",
    "cat", "chair", "cow", "diningtable", "dog", "horse", "motorbike", "person",
    "pottedplant", "sheep", "sofa", "train", "tvmonitor"
]
