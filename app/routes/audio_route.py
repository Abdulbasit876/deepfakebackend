from flask import Blueprint, request, jsonify, current_app
from app.services.hive_service import HiveService
from app.services.supabase_service import SupabaseService
from app.middlewares.auth_middleware import token_required

audio_blueprint = Blueprint('audio_blueprint', __name__)

@audio_blueprint.route('/detect/audio', methods=['POST'])
@token_required
def detect_audio():
    data = request.get_json()
    if not data or 'audio_url' not in data:
        return jsonify({"error": "Missing audio_url parameter"}), 400
        
    audio_url = data['audio_url']
    try:
        hive_service = HiveService(current_app.config['HIVE_API_KEY'])
        supabase_service = SupabaseService(current_app.config['SUPABASE_URL'], current_app.config['SUPABASE_SERVICE_KEY'])

        report = hive_service.analyze_media_url(audio_url)
        supabase_service.save_detection_report(request.user_id, "audio", audio_url, report)

        return jsonify({"status": "success", "media_url": audio_url, "data": report}), 200
    except Exception as e:
        return jsonify({"status": "failed", "error": str(e)}), 500