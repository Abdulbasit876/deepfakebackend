from flask import Blueprint, jsonify

bp = Blueprint('base', __name__)


@bp.route('/', methods=['GET'])
def index():
	return jsonify({'status': 'ok', 'message': 'Deepfake backend running'})

