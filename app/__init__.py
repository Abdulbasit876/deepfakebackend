from flask import Flask, request  # ✅ request upar import karo
from app.config import Config
from flask_cors import CORS

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    CORS(app, resources={r"/api/*": {"origins": "*"}}, supports_credentials=True)

    from app.routes.image_route import image_blueprint
    from app.routes.video_route import video_blueprint
    from app.routes.audio_route import audio_blueprint
    from app.routes.history_route import history_blueprint

    app.register_blueprint(image_blueprint, url_prefix='/api/v1')
    app.register_blueprint(video_blueprint, url_prefix='/api/v1')
    app.register_blueprint(audio_blueprint, url_prefix='/api/v1')
    app.register_blueprint(history_blueprint, url_prefix='/api/v1')

    @app.before_request
    def handle_options():
        if request.method == 'OPTIONS':  # ✅ ab error nahi aayega
            return '', 200, {
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Methods': 'POST, GET, OPTIONS, PUT, DELETE',
                'Access-Control-Allow-Headers': 'Content-Type, Authorization'
            }

    return app