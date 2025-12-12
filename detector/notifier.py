import smtplib
import threading
import time
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from config import Config


class Notifier:
    def __init__(self):
        self.last_notification_time = 0
        self.lock = threading.Lock()

    def notify_detection(self, detection_info):
        """
        Send an email notification for a detection, with debouncing.
        detection_info should be a dict with keys: class, confidence, timestamp
        """
        current_time = time.time()

        with self.lock:
            if current_time - self.last_notification_time < Config.DEBOUNCE_SECONDS:
                return

            self.last_notification_time = current_time

        # Send email in a background thread to avoid blocking
        thread = threading.Thread(
            target=self._send_email,
            args=(detection_info,),
            daemon=True
        )
        thread.start()

    def _send_email(self, detection_info):
        """Send email asynchronously."""
        try:
            subject = f"Object Detection Alert: {detection_info.get('class', 'Unknown')}"
            confidence = detection_info.get('confidence', 0.0)
            timestamp = detection_info.get('timestamp', 'Unknown')

            body = f"""
Detected: {detection_info.get('class', 'Unknown')}
Confidence: {confidence:.2f}
Timestamp: {timestamp}

See attached 10-second video clip for visual confirmation.

This is an automated alert from your Home Lab Detection Server.
            """

            msg = MIMEMultipart()
            msg['From'] = Config.EMAIL_FROM
            msg['To'] = Config.EMAIL_TO
            msg['Subject'] = subject
            msg.attach(MIMEText(body, 'plain'))
            
            # Attach video clip if available
            if 'video_path' in detection_info and detection_info['video_path']:
                video_path = detection_info['video_path']
                if os.path.exists(video_path):
                    with open(video_path, 'rb') as video_file:
                        video_part = MIMEBase('application', 'octet-stream')
                        video_part.set_payload(video_file.read())
                        encoders.encode_base64(video_part)
                        video_part.add_header(
                            'Content-Disposition',
                            f'attachment; filename="{os.path.basename(video_path)}"'
                        )
                        msg.attach(video_part)
                    # Clean up video file after sending
                    try:
                        os.remove(video_path)
                        print(f"[NOTIFIER] Cleaned up video: {video_path}")
                    except:
                        pass

            server = smtplib.SMTP(Config.SMTP_SERVER, Config.SMTP_PORT)
            server.starttls()
            server.login(Config.SMTP_USER, Config.SMTP_PASS)
            server.send_message(msg)
            server.quit()

            print(f"[NOTIFIER] Email sent for {detection_info.get('class', 'Unknown')} detection")
        except Exception as e:
            print(f"[NOTIFIER] Failed to send email: {e}")
