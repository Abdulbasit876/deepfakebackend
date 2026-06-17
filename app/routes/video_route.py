import os
import tempfile
import subprocess
import shutil
from flask import Blueprint, request, jsonify, current_app
from app.services.hive_service import HiveService
from app.services.supabase_service import SupabaseService
from app.middlewares.auth_middleware import token_required

video_blueprint = Blueprint('video_blueprint', __name__)

def compress_video_file(input_path, output_path):
    # Naya aur sahi path jo aapne bataya
    ffmpeg_path = r"D:\ffmpeg-8.1.1-essentials_build\bin\ffmpeg.exe"
    
    if not os.path.exists(ffmpeg_path):
        raise FileNotFoundError(f"FFmpeg executable not found at: {ffmpeg_path}. Check the folder name!")

    cmd = [
        ffmpeg_path, '-y', '-i', input_path, 
        '-vcodec', 'libx264', '-crf', '28', 
        '-vf', 'scale=640:-1', '-acodec', 'aac', 
        output_path
    ]
    subprocess.run(cmd, check=True)
@video_blueprint.route('/detect/video', methods=['POST'])
@token_required
def detect_video():
    if 'video' not in request.files:
        return jsonify({"error": "No video file provided"}), 400
    
    video_file = request.files['video']
    
    # 1. Temporary folder mein kaam karna
    with tempfile.TemporaryDirectory() as tmp_dir:
        input_path = os.path.join(tmp_dir, "input.mp4")
        compressed_path = os.path.join(tmp_dir, "compressed.mp4")
        
        video_file.save(input_path)
        
        # 2. Compress Video
        compress_video_file(input_path, compressed_path)
        
        # 3. Read compressed bytes for Hive AI
        with open(compressed_path, 'rb') as f:
            compressed_bytes = f.read()
            
        # 4. Hive AI Analysis (Bytes bhej rahe hain)
        hive_service = HiveService(current_app.config['HIVE_API_KEY'])
        report = hive_service.analyze_video(compressed_bytes)
        
        # 5. Upload to Supabase Storage
        supabase_service = SupabaseService(current_app.config['SUPABASE_URL'], current_app.config['SUPABASE_SERVICE_KEY'])
        
        # Bucket ka naam check kar lein (e.g., 'videos')
        file_name = f"videos/{request.user_id}_{os.urandom(4).hex()}.mp4"
        video_url = supabase_service.upload_file_bytes("detections", file_name, compressed_bytes, "video/mp4")
        
        # 6. Save Report in Database
        supabase_service.save_detection_report(request.user_id, "video", video_url, report)
        print(f"✅ Hive Video Analysis Report: {report}")
        return jsonify({
            "status": "success",
            "media_url": video_url,
            "data": report
        }), 200