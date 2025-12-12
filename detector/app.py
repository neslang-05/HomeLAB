#!/usr/bin/env python3
import os
import signal
import sys
from camera import Camera
from detector import MobileNetDetector
from notifier import Notifier
from web import create_app
from config import Config


def main():
    # Set offscreen rendering for headless environments
    os.environ['QT_QPA_PLATFORM'] = 'offscreen'

    print("[APP] Initializing detector and notifier...")
    detector = MobileNetDetector()
    notifier = Notifier()

    print("[APP] Starting camera thread...")
    camera = Camera(detector, notifier)
    camera.start()

    print("[APP] Creating Flask app...")
    app = create_app(camera)

    def signal_handler(sig, frame):
        """Handle graceful shutdown."""
        print("\n[APP] Shutdown signal received")
        camera.stop()
        sys.exit(0)

    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    print(f"[APP] Starting web server on {Config.HOST}:{Config.PORT}")
    try:
        app.run(
            host=Config.HOST,
            port=Config.PORT,
            debug=False,
            threaded=True,
            use_reloader=False
        )
    except KeyboardInterrupt:
        print("\n[APP] Interrupted")
        camera.stop()


if __name__ == '__main__':
    main()
