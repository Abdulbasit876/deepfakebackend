from flask import Blueprint, request, jsonify, current_app
from app.services.hive_service import HiveService
from app.services.supabase_service import SupabaseService
from app.services.compressor import MediaCompressor
from app.middlewares.auth_middleware import token_required
import uuid

# Aapka original blueprint name bilkul same rakha hai
image_blueprint = Blueprint('image_blueprint', __name__)

@image_blueprint.route('/detect/image', methods=['POST'])
@token_required
def detect_image():
    # 1. Check karna ke request mein 'image' nam ki file maujood hai ya nahi
    if 'image' not in request.files:
        return jsonify({"status": "failed", "error": "Missing 'image' file parameter in form-data"}), 400
        
    image_file = request.files['image']
    
    # 2. Agar user ne koi file select hi nahi ki
    if image_file.filename == '':
        return jsonify({"status": "failed", "error": "No file selected"}), 400
        
    try:
        # Services initialize karna
        hive_service = HiveService(current_app.config['HIVE_API_KEY'])
        supabase_service = SupabaseService(current_app.config['SUPABASE_URL'], current_app.config['SUPABASE_SERVICE_KEY'])

        # 3. File se direct raw bytes uthana
        raw_bytes = image_file.read()
        
        # 4. Image bytes ko compress karna (Aapka compressor module)
        compressed_bytes = MediaCompressor.compress_image_bytes(raw_bytes)
        
        # 5. Supabase ke liye folder path aur unique name set karna
        filename = f"images/{request.user_id}/{uuid.uuid4()}.jpg"
        
        # Supabase Storage par bytes upload karna
        public_url = supabase_service.upload_file_bytes("detections", filename, compressed_bytes, "image/jpeg")
        # 6. 🔥 FIX: Naye unified Hive Service function ko direct bytes pass karna
        # (Ab base64 ka sara kaam internally service file khud sambhal legi)
        report = hive_service.analyze_image(compressed_bytes)
        print(f"✅ Hive Image Analysis Report: {report}")    
        # 7. Supabase Database mein report aur image url save karna
        supabase_service.save_detection_report(request.user_id, "image", public_url, report)

        # Kamyabi ka response!
        
        return jsonify({
            "status": "success", 
            "media_url": public_url, 
            "data": report
        }), 200

    except Exception as e:
        return jsonify({"status": "failed", "error": str(e)}), 500