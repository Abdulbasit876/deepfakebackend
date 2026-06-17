from flask import Blueprint, jsonify, current_app, request
from app.services.supabase_service import SupabaseService
from app.middlewares.auth_middleware import token_required

history_blueprint = Blueprint('history_blueprint', __name__)

@history_blueprint.route('/user/history', methods=['GET'])
@token_required
def get_history():
    try:
        supabase_service = SupabaseService(current_app.config['SUPABASE_URL'], current_app.config['SUPABASE_SERVICE_KEY'])
        user_records = supabase_service.get_user_history(request.user_id)
        return jsonify({"status": "success", "records": user_records}), 200
    except Exception as e:
        return jsonify({"status": "failed", "error": str(e)}), 500