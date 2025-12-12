from flask import Flask, render_template, Response, jsonify
from flask_httpauth import HTTPBasicAuth
from config import Config


def create_app(camera):
    """Create and configure the Flask application."""
    app = Flask(__name__, template_folder='templates', static_folder='static')
    auth = HTTPBasicAuth()

    @auth.verify_password
    def verify_password(username, password):
        """Verify BasicAuth credentials."""
        return username == Config.AUTH_USER and password == Config.AUTH_PASS

    @app.route('/')
    @auth.login_required
    def index():
        """Serve the main HTML page."""
        return render_template('index.html')

    @app.route('/video_feed')
    @auth.login_required
    def video_feed():
        """MJPEG video stream endpoint."""
        return Response(
            camera.mjpeg_generator(),
            mimetype='multipart/x-mixed-replace; boundary=frame'
        )

    @app.route('/status')
    @auth.login_required
    def status():
        """JSON status endpoint."""
        return jsonify(camera.get_detection_status())

    @app.route('/snapshot')
    @auth.login_required
    def snapshot():
        """Get the latest JPEG frame."""
        jpeg = camera.get_last_jpeg()
        if jpeg:
            return Response(jpeg, mimetype='image/jpeg')
        return "No frame available", 503

    return app
