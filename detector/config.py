import os
from dotenv import load_dotenv

# Load environment variables from .env if present
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ENV_PATH = os.path.join(BASE_DIR, ".env")
load_dotenv(ENV_PATH)

# MobileNet-SSD class labels
CLASSES = [
    "background",
    "aeroplane",
    "bicycle",
    "bird",
    "boat",
    "bottle",
    "bus",
    "car",
    "cat",
    "chair",
    "cow",
    "diningtable",
    "dog",
    "horse",
    "motorbike",
    "person",
    "pottedplant",
    "sheep",
    "sofa",
    "train",
    "tvmonitor",
]


class Config:
    def __init__(self) -> None:
        # Server configuration
        self.HOST = os.getenv("HOST", "0.0.0.0")
        self.PORT = int(os.getenv("PORT", "5000"))

        # Basic Auth
        self.AUTH_USER = os.getenv("AUTH_USER", "admin")
        self.AUTH_PASS = os.getenv("AUTH_PASS", "changeme")

        # Camera configuration
        self.WEBCAM_INDEX = int(os.getenv("WEBCAM_INDEX", "0"))
        self.WIDTH = int(os.getenv("WIDTH", "320"))
        self.HEIGHT = int(os.getenv("HEIGHT", "240"))

        # Detection configuration
        self.TARGET_CLASS = os.getenv("TARGET_CLASS", "person")
        self.INFER_EVERY = int(os.getenv("INFER_EVERY", "3"))
        self.MOTION_THRESHOLD = float(os.getenv("MOTION_THRESHOLD", "10000"))
        self.CONFIDENCE_THRESHOLD = float(os.getenv("CONFIDENCE_THRESHOLD", "0.5"))
        self.NOTIFY_DEBOUNCE_SECONDS = int(
            os.getenv("NOTIFY_DEBOUNCE_SECONDS", "60")
        )

        # Email / SMTP configuration
        self.SMTP_HOST = os.getenv("SMTP_HOST", "")
        self.SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
        self.SMTP_USER = os.getenv("SMTP_USER", "")
        self.SMTP_PASS = os.getenv("SMTP_PASS", "")
        self.SMTP_USE_TLS = os.getenv("SMTP_USE_TLS", "true").lower() == "true"
        self.SMTP_USE_SSL = os.getenv("SMTP_USE_SSL", "false").lower() == "true"

        self.EMAIL_FROM = os.getenv("EMAIL_FROM", "lab-detector@example.com")
        self.EMAIL_TO = os.getenv("EMAIL_TO", "you@example.com")
        self.EMAIL_SUBJECT = os.getenv(
            "EMAIL_SUBJECT", "HomeLAB Alert: Person Detected"
        )

        # Model paths
        default_model_dir = os.path.join(BASE_DIR, "model")
        self.PROTOTXT_PATH = os.getenv(
            "PROTOTXT_PATH",
            os.path.join(default_model_dir, "MobileNetSSD_deploy.prototxt"),
        )
        self.MODEL_PATH = os.getenv(
            "MODEL_PATH",
            os.path.join(default_model_dir, "MobileNetSSD_deploy.caffemodel"),
        )